# ACCIASSIST Architecture

## 1. Architecture decisions

ACCIASSIST should start as a modular web application, not as a collection of independently deployed microservices. The API, background worker, database, and object storage can run as separate Docker Compose services while remaining simple to develop and test.

| Concern | Initial choice | Responsibility |
|---|---|---|
| Web client | React + Vite | Guided dossier workflow, uploads, review, report download |
| API | FastAPI | Validation, authorization, dossier operations, job creation, report requests |
| Structured data | PostgreSQL | Dossiers, people, vehicles, media metadata, jobs, predictions, reports |
| File storage | MinIO | Original evidence, derived annotations, and generated PDFs |
| Background work | Redis + RQ worker | Asynchronous image analysis and report generation |
| Model development | Python notebook + PyTorch/Ultralytics | Dataset inspection, experiments, evaluation, and model export |
| Local deployment | Docker Compose | Repeatable development environment |

Keep the inference code in a Python package that can be imported by the worker. A separate networked Computer Vision service can be introduced later if model deployment needs to scale independently; it is unnecessary for the first academic MVP.

## 2. Component diagram

```mermaid
flowchart LR
    U[Driver] --> FE[React + Vite]
    FE -->|REST / HTTPS| API[FastAPI modular backend]
    API --> DB[(PostgreSQL)]
    API --> OBJ[(Private MinIO storage)]
    API --> Q[(Redis job queue)]
    API --> RAG[Optional insurer RAG assistant]
    RAG --> KB[(Permission-filtered insurer knowledge index)]
    Q --> W[Python RQ worker]
    W --> CV[CV inference package<br/>PyTorch + Ultralytics + OpenCV]
    W --> OBJ
    W --> DB
    API --> PDF[PDF report service]
    PDF --> OBJ
    FE -->|Poll job status / fetch results| API

    NB[Offline training notebook] --> DATA[SYNDCAR dataset]
    NB --> ART[Versioned model artifacts]
    ART -. deployed by configuration .-> CV
```

The notebook is an offline development tool. It is not part of the production request path and must not be used to serve predictions to the web client.

The RAG assistant is a separate, optional text-retrieval capability for authorized insurer staff. It is not part of Computer Vision inference and must not be enabled until the insurer approves the data sources, access rules, and model-processing arrangement.

## 3. Main request flows

### Create a dossier and upload evidence

1. The client creates an accident dossier through the API.
2. The API validates user-declared data and stores it in PostgreSQL.
3. The client uploads each image through the API; the API stores the unchanged original in private MinIO storage and records its object key and metadata.
4. The user can review or remove evidence according to the application's retention policy.

### Analyze an image

1. The client requests analysis for a media item.
2. The API creates an `AnalysisJob` with `pending` status, enqueues its ID in Redis, and returns `202 Accepted` with a job ID.
3. The worker loads the original from MinIO, preprocesses a separate in-memory copy, and runs the configured model artifacts.
4. The worker saves annotated images or masks as derived objects, stores structured predictions and model versions in PostgreSQL, and marks the job `succeeded` or `failed`.
5. The client polls the job endpoint and presents results as preliminary predictions for user review.

### Generate a report

1. The client requests a report for a dossier.
2. The backend reads the dossier, user declarations, reviewed predictions, and relevant media metadata.
3. The report service generates a PDF, stores it in MinIO, and returns a controlled download link.

Do not put image bytes, masks, or PDFs in PostgreSQL. Store object keys and metadata there. Keep original uploads immutable; all preprocessing and annotations are derived files.

## 4. Backend module boundaries

Start with one FastAPI codebase and separate responsibilities by module:

- `api`: request/response routes and dependency wiring.
- `schemas`: validated API payloads.
- `models` and `database`: persistence models, sessions, and migrations.
- `services`: dossier, media, analysis-job, and report orchestration.
- `storage`: private MinIO operations and safe object naming.
- `computer_vision`: model loading, preprocessing, inference, and serialization.
- `worker`: Redis/RQ job entry points and retry/failure handling.

The API owns authorization and job creation. The worker owns long-running inference. The CV package should accept a media file and a model configuration and return typed predictions; it should not access the database or accept user identity decisions.

## 5. Optional insurer RAG assistant

The proposed “Assurance X” use case is a staff-facing assistant to help manage and understand incident case files. RAG (Retrieval-Augmented Generation) retrieves relevant passages from an approved knowledge collection and supplies them as context to a language model. It does not train a damage model, and it is not required for the initial CV MVP.

Potential indexed sources include insurer-approved, versioned claims procedures, checklists, policy/product documents, and case-file documents the requesting staff member is allowed to access. The API must authenticate the user and apply role, insurer, and case-level authorization **before** retrieval; a prompt instruction alone is not an access-control boundary. Retrieval must never expose another insurer's or claimant's documents. Answers should cite the source document and passage, identify uncertainty, and abstain when the sources do not support an answer.

The assistant may summarize a dossier or flag documents that appear missing for a human to verify. It must not decide fault, coverage, claim acceptance, compensation, or repair costs, nor silently write into the official case record. Any updates should require an explicit user action and retain an audit trail. The model provider, vector index, data residency, retention, and whether case files may be indexed are undecided and require insurer approval and privacy review. No insurer integration or RAG service is implemented yet.

## 6. Data boundaries

| Entity | Stored in | Important distinction |
|---|---|---|
| Accident, driver, vehicle | PostgreSQL | User-declared information |
| Media metadata | PostgreSQL | Object key, media type, capture angle, quality state |
| Original image/video | MinIO | Immutable source evidence |
| Analysis job | PostgreSQL + Redis | PostgreSQL is the status source of truth; Redis is the queue |
| Prediction | PostgreSQL | Model output, confidence, model version, review state |
| Annotated image or mask | MinIO | Derived output linked to a prediction |
| Report metadata and PDF | PostgreSQL + MinIO | PDF is a generated, versioned artifact |
| Model weights and training runs | Local/approved model artifact storage | Never commit large weights or private accident media to Git |

Every displayed result must preserve provenance: user declaration, model prediction, or system-generated text. A prediction must not silently overwrite what a user entered.

## 7. Training baseline and dataset limits

The notebook uses the supplied local folder `computer-vision/SYNDCAR/`, originally published as [SYNDCAR on Mendeley Data](https://data.mendeley.com/datasets/hzpj48krdt/1) under CC BY 4.0. The supplied images show a Citroën Ami. The archive contains 245 images, four damage classes annotated with bounding boxes, and 28 vehicle-part classes annotated with polygons. The labels describe damage types and vehicle components; they do not represent vehicle categories or driving-license requirements.

Train these as two separate experiments:

1. Damage **object detection** from the damage bounding-box labels.
2. Vehicle-part **instance segmentation** from the part polygon labels.

SYNDCAR does **not** provide damage segmentation masks. These experiments therefore do not complete the original damage-segmentation objective. Because all supplied images show one vehicle model, the dataset is suitable for validating the training pipeline or an Ami-specific demo, not for claiming generalization to other car models or real-world performance. A later general-purpose model needs diverse vehicles and incidents, a separately licensed dataset with damage masks, and evaluation on representative real images.

For a fresh workspace, download the archive from the public Mendeley dataset page and extract it under `computer-vision/SYNDCAR/`. The notebook creates separate YOLO layouts under the ignored `computer-vision/processed/` folder and keeps image-device groups intact: ID1 for training, ID2 for validation, and ID3–ID5 for test. This is only a device-held-out split, not a vehicle- or accident-held-out evaluation. All supplied images show an Ami; the 21-image test split has only seven damage-positive images and 14 images with empty damage labels. Do not use these metrics to claim performance on other vehicles. Preserve the dataset citation and CC BY 4.0 attribution in project reports.

Do not use the supplied `prepare_dataset.py` unchanged: its YOLO config points train and validation at the same images, and its COCO converter does not emit polygon segmentation data correctly. The notebook validates the source annotations and prepares the two YOLO tasks without modifying the original dataset.

Notebook: [`computer-vision/notebooks/01_syndcar_training.ipynb`](../computer-vision/notebooks/01_syndcar_training.ipynb)

### YOLO training in plain language

The notebook prepares examples and labels, then starts one training run for each task whose `RUN_*_TRAINING` switch is set to `True`. If both are enabled, the notebook runs them one after the other; it does not train both models simultaneously.

1. A labeled image tells YOLO the object class and where it is: a rectangle for damage detection, or a polygon for vehicle-part segmentation.
2. YOLO starts from general-purpose pretrained weights (`yolov8n.pt` for detection and `yolov8n-seg.pt` for segmentation), rather than learning all visual features from zero.
3. During training, the model predicts on training images, compares its predictions with the labels, and updates its weights over repeated epochs.
4. Validation images help monitor training and select a checkpoint. The held-out test split is for final evaluation, not for tuning the model.
5. The resulting `best.pt` file contains learned weights. The application can load those weights later for inference; inference makes predictions but does not train or update the model.

The damage experiment learns damage **detection**, not damage-mask segmentation. The parts experiment learns vehicle-part segmentation and is a distinct task.

## 8. Repository layout

```text
frontend/                         React + TypeScript + Vite client
  src/api/                        Typed HTTP client
backend/                          FastAPI API
  app/api/routes/                 Versioned API route modules
  tests/                          Backend tests
docker-compose.yml                Local gateway and infrastructure services
computer-vision/
  SYNDCAR/                          Local source dataset (ignored by Git)
  processed/                        Prepared YOLO splits (ignored by Git)
  notebooks/                       Offline experiments
  src/inference/                   Reusable inference code
  runs/                            Training outputs (ignored by Git)
  weights/                         Exported model artifacts (ignored by Git)
docs/architecture.md               This architecture
```

The application starter currently includes a frontend shell, an API health endpoint, and local Compose definitions. Dossier routes, database persistence, authentication, file upload, job processing, model inference, metrics, and centralized logs remain future implementation work. The Docker Compose gateway uses the local Docker provider; do not expose its Docker socket or development dashboard to untrusted networks.

## 9. Suggested implementation order

1. Inspect the supplied SYNDCAR archive and prepare the device-held-out splits in the notebook.
2. Run the damage-detection and parts-segmentation experiments separately as an Ami-specific pipeline baseline; record dataset version, metrics, and limitations.
3. Implement the API, PostgreSQL schema, private file storage, and dossier workflow.
4. Add the Redis-backed worker and integrate one model artifact behind the typed inference interface.
5. Add prediction review and PDF generation.
6. Only after insurer authorization, scope and implement the RAG assistant with document citations, access controls, retention rules, and human review.
7. Before claiming support for other vehicles, obtain or curate a diverse, authorized, properly annotated real-image dataset and evaluate on separate vehicles/incidents.
8. Add tests, retention/deletion behavior, monitoring, and deployment hardening.

Do not start with video processing, repair estimates, or a complex model-serving platform. RAG is an optional insurer-facing extension, not a prerequisite for the first end-to-end milestone.
