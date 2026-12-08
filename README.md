# ACCIASSIST
## Intelligent Post-Accident Assistant

**Project type:** Academic project — Computer Vision, Intelligent Application Development & Deployment, MLOps  
**Initial target market:** Morocco  
**Status:** Concept and architecture planning

> This document describes the proposed system. Features, technologies, and workflows are targets for development, not claims that they are already implemented or validated.

---

## 1. Project Overview

ACCIASSIST is an intelligent application designed to assist drivers in documenting road accidents and organizing the information needed to prepare a preliminary digital accident report.

After a road incident, drivers may face difficulties collecting the necessary information, documenting vehicle damage, and organizing visual evidence. The process can become stressful, especially when vehicles obstruct traffic or when drivers are unsure which information to collect.

ACCIASSIST aims to simplify this process through a guided digital workflow combining:

- Structured accident information collection
- Guided photo and video capture
- Computer Vision-based vehicle component detection
- Vehicle damage detection and segmentation
- Intelligent assistance throughout the documentation process
- Automatic generation of a preliminary PDF report

The application is designed to help drivers document an incident more efficiently while keeping the user in control of all important decisions.

## 2. Project Objectives

The main objectives of ACCIASSIST are:

1. Provide a simple and guided interface for documenting a road accident.
2. Collect structured information about the accident, drivers, and vehicles.
3. Help users capture relevant visual evidence from appropriate angles.
4. Train and integrate Computer Vision models capable of detecting vehicle components and segmenting visible damage.
5. Associate detected damage with the corresponding vehicle components.
6. Generate a structured digital report containing declared information and visual analysis results.
7. Develop a reproducible machine learning workflow covering dataset preparation, training, evaluation, deployment, and monitoring.

## 3. Safety and Scope

ACCIASSIST is an assistance and documentation tool.

It does not:

- Replace emergency services or competent authorities.
- Replace an official accident report.
- Determine legal responsibility or fault.
- Provide a definitive mechanical diagnosis.
- Guarantee repair costs or insurance compensation.
- Decide automatically whether a vehicle is safe to move.

If an accident involves injuries, immediate danger, fire, or another emergency, the application must prioritize contacting the appropriate emergency services or authorities.

Users must only capture photos or videos from a safe position. The application must never encourage a driver to enter traffic or approach a dangerous vehicle to obtain better images.

Any guidance concerning the movement of vehicles must be validated against applicable Moroccan procedures and competent authorities.

---

## 4. Target User

The primary user is the driver involved in a road accident.

The application is designed for drivers who need to:

- Document an accident.
- Record information about the involved parties.
- Capture vehicle damage.
- Organize photos and videos.
- Review preliminary Computer Vision results.
- Generate and retrieve a digital report.

A future version may include additional interfaces for insurance professionals, repair specialists, or fleet managers.

---

## 5. Main Application Workflow

The application follows a guided, step-by-step process.

### Step 1 — Create an accident dossier

The user starts a new accident dossier.

The application generates a unique accident identifier and records the creation date and time.

### Step 2 — Safety check

The application asks the user to confirm whether:

- Anyone appears injured.
- There is an immediate danger.
- The vehicle presents a visible hazard.
- The accident is obstructing traffic.

The application displays appropriate safety guidance before allowing documentation to continue.

### Step 3 — Collect accident information

The user provides information such as:

- Accident date and time
- Accident location
- Number of vehicles involved
- Brief description of the incident
- Optional additional observations

Location information must only be collected with the user's permission.

### Step 4 — Register the vehicles

For each vehicle, the user can provide:

- Make
- Model
- Year
- Registration number, if necessary
- Vehicle color
- Driver information
- Insurance information, where applicable

The initial version relies on manual vehicle information entry.

Automatic vehicle make and model recognition may be considered in a later version.

### Step 5 — Capture visual evidence

The application guides the user through a structured capture process.

Recommended photo categories:

- Front view
- Rear view
- Left side
- Right side
- Close-up of visible damage
- Relevant scene overview

The user may also record a short contextual video.

Photos and videos must be captured from a safe position. The application should not require the user to walk around the accident scene if doing so is dangerous.

### Step 6 — Validate media quality

Before running the Computer Vision models, the application checks whether the media is suitable for analysis.

Possible checks include:

- Image resolution
- Blur
- Brightness
- Image readability
- Missing capture angles
- Duplicate or near-duplicate frames

The user may be asked to retake an image if its quality is insufficient.

### Step 7 — Run Computer Vision analysis

The backend processes the submitted media.

The analysis includes:

1. Vehicle component detection
2. Visible damage detection and segmentation
3. Association between damage and vehicle components
4. Optional estimation of relative damage area, subject to suitable image and model validation
5. Storage of model predictions and visual annotations

The application displays the results as preliminary observations.

### Step 8 — Review the results

The user can review:

- Detected vehicle components
- Predicted damage categories
- Segmentation masks
- Confidence scores
- Original and annotated images

The user may flag incorrect predictions or add observations.

Model predictions must remain distinguishable from information declared by the user.

### Step 9 — Generate the report

The application generates a preliminary PDF report containing:

- Accident dossier identifier
- Accident information
- Driver and vehicle information
- Original visual evidence
- Annotated images
- Detected components
- Predicted damage
- Model version
- Limitations and disclaimer

The report is a documentation aid, not an official accident report or expert assessment.

---

## 6. Computer Vision Module

Computer Vision is a central component of ACCIASSIST.

The project includes two distinct model tasks.

**Current training baseline vs. product goal:** The original product goal below remains vehicle component detection and damage segmentation. SYNDCAR does not provide labels for that exact pair of tasks. The first experiments therefore use damage bounding boxes for damage detection and vehicle-part polygons for part segmentation, as documented in [the dataset and architecture notes](docs/architecture.md). These are separate baseline tasks, not a substitute for damage-mask segmentation.

The supplied SYNDCAR images show a Citroën Ami. The archive contains 245 images, four visible-damage classes (`Broken_Glass`, `Cracks`, `Scratches`, `Broken_Lights`), and 28 vehicle-part classes. Its annotations include 1,295 damage boxes and 3,309 part polygons. These labels concern damage and car components; they do not represent vehicle types or whether a vehicle requires a driving license. In particular, `license_plate` means the visible registration plate, not the driver's license.

This single-model, small dataset is suitable for validating the training pipeline or an Ami-specific demo, but not for claiming generalization to ordinary passenger cars or the broader insurance market. Many annotations across a small number of images are not equivalent to many independent vehicles or incidents.

### 6.1 Vehicle Component Detection

The first model identifies visible vehicle components.

Examples include:

- Front bumper
- Rear bumper
- Hood
- Doors
- Fenders
- Headlights
- Taillights
- Windshield
- Windows
- Side mirrors
- Wheels
- Trunk
- Roof

A detection model such as YOLO may be used as the starting point.

The model will be fine-tuned using an appropriate annotated dataset.

### 6.2 Vehicle Damage Segmentation

The second model identifies and segments visible damage.

Potential damage categories include:

- Scratch
- Dent
- Crack
- Broken component
- Missing component

The final taxonomy must be adapted to the selected dataset and its annotation structure.

A segmentation architecture such as YOLO Segmentation or Mask R-CNN may be evaluated.

### 6.3 Damage-to-Component Association

After detection and segmentation, the application associates each damage region with the corresponding vehicle component.

For example:

- A detected dent may be associated with the front bumper.
- A broken headlight may be associated with the left headlight component.
- A scratch may be associated with a detected door.

Spatial overlap or Intersection over Union (IoU) can be evaluated as an initial association strategy. It is a heuristic, not a guarantee that damage belongs to a particular component, and its results must remain reviewable by the user.

### 6.4 Evaluation

The models will be evaluated using appropriate metrics.

For detection:

- Precision
- Recall
- F1-score
- mAP@50
- mAP@50:95

For segmentation:

- Mask IoU
- Dice coefficient
- Mask mAP

The evaluation should include per-class performance and error analysis.

Dataset splitting must avoid leakage between images belonging to the same accident, vehicle, video sequence, or acquisition device when applicable.

### 6.5 Dataset Strategy

Potential datasets include SYNDCAR for the initial baseline, plus additional appropriately licensed and annotated data for the final model objectives. CarDD may be evaluated later, but its official download process requires submitting a licensing form to its authors.

Before selecting a dataset, the project must verify:

- Dataset license
- Annotation quality
- Compatibility of class labels
- Class imbalance
- Image resolution
- Domain gap between dataset images and real-world Moroccan conditions

A local validation dataset may be created to evaluate the models under different lighting conditions, vehicle types, camera angles, and image qualities.

---

## 7. Intelligent Application Module

The intelligent application module coordinates the accident documentation workflow and integrates the Computer Vision services.

It is responsible for:

- Guiding the user through the accident dossier
- Collecting structured information
- Managing media uploads
- Triggering analysis
- Retrieving model predictions
- Displaying analysis results
- Generating the final report

An optional conversational assistant may help users understand the workflow and explain the meaning of the preliminary results.

The assistant must not invent information, modify model predictions without justification, determine legal liability, or provide definitive mechanical conclusions.

The assistant should distinguish between:

- User-declared information
- Computer Vision predictions
- System-generated observations
- Information that requires professional verification

### Optional RAG assistant for insurer incident files

A future staff-facing assistant may help claims handlers at an insurer (placeholder: “Assurance X”) search incident dossiers and the insurer's approved procedures. Retrieval-Augmented Generation (RAG) retrieves relevant passages from authorized documents to ground an answer; it does not train a new Computer Vision model or replace CV analysis.

Potential sources include versioned claims procedures, checklists, policy/product documents, and case documents the staff member is authorized to access. Answers should cite the source document and relevant passage, identify uncertainty, and say when the available sources do not support an answer. Retrieval must enforce user, role, case, and insurer boundaries; one insurer's or claimant's files must never be exposed to another. Indexing and any external model processing require the insurer's approval and a documented privacy/data-retention review.

The assistant may summarize a file or identify potentially missing documents for human verification. It must not decide fault, coverage, claim acceptance, compensation, or repair costs, and must not silently alter dossier data or model predictions. This is a proposed capability only; no insurer integration or RAG service is implemented yet.

---

## 8. System Architecture

See [docs/architecture.md](docs/architecture.md) for the component diagram, asynchronous analysis flow, proposed data boundaries, and implementation sequence.

The application follows a modular architecture.

### Frontend

**React + Vite**

Responsibilities:

- User interface
- Accident dossier creation
- Guided information collection
- Media upload
- Analysis visualization
- Report download

The interface should be responsive and designed primarily for mobile use.

### Backend

**FastAPI**

Responsibilities:

- REST API
- Business logic
- Accident dossier management
- Authentication and authorization
- Media management
- Computer Vision integration
- Report generation

### Database

**PostgreSQL**

Stores structured information such as:

- Accident dossiers
- Drivers
- Vehicles
- Media metadata
- Detection results
- Damage segmentation metadata
- Model versions
- Reports

### Object Storage

**MinIO**

Stores files such as:

- Original photos
- Original videos
- Extracted video frames
- Annotated images
- Segmentation masks
- Generated PDF reports

Original media must remain unchanged. Processing should be performed on separate copies.

### Computer Vision Service

**Python + PyTorch + OpenCV**

Responsibilities:

- Media preprocessing
- Model inference
- Vehicle component detection
- Damage segmentation
- Post-processing
- Prediction serialization

Keep inference code independent from backend business logic; initially run it in a Python worker rather than deploying another network service.

For the first prototype, keep model inference in a Python package executed by a Redis-backed background worker; this avoids adding a separately deployed model service before it is needed. See [the detailed architecture](docs/architecture.md).

### Initial training dataset

The first training notebook uses [SYNDCAR](https://data.mendeley.com/datasets/hzpj48krdt/1), a dataset listed under CC BY 4.0. Its local copy is under `computer-vision/SYNDCAR/`. It has 245 images: damage boxes for four damage classes and polygon annotations for 28 vehicle-part classes. Train these as two distinct tasks: damage object detection and vehicle-part instance segmentation.

SYNDCAR does not include damage masks, so it cannot train the damage-segmentation model originally envisioned for the project. The supplied preparation script is not used: it assigns the same images to train and validation, and its COCO path does not correctly serialize polygon masks. The notebook instead makes device-held-out YOLO splits in an ignored `computer-vision/processed/` directory. Use results to validate the pipeline, not to claim real-world performance. See [the architecture document](docs/architecture.md) and [the training notebook](computer-vision/notebooks/01_syndcar_training.ipynb) for the workflow and caveats.

### Deployment

**Docker and Docker Compose**

Used to run the application services in a reproducible environment.

---

## 9. Proposed Database Entities

### Accident

- id
- accident_date
- accident_location
- description
- safety_status
- created_at
- updated_at

### Driver

- id
- accident_id
- name
- contact_information

### Vehicle

- id
- accident_id
- make
- model
- year
- registration_number
- color

### Media

- id
- accident_id
- vehicle_id
- media_type
- file_path
- capture_angle
- quality_status
- uploaded_at

### Detection

- id
- media_id
- component_class
- bounding_box
- confidence
- model_version

### DamageMask

- id
- media_id
- damage_class
- segmentation_mask
- confidence
- associated_component
- relative_area

### ModelVersion

- id
- model_name
- version
- dataset_version
- evaluation_metrics
- deployment_status

### Report

- id
- accident_id
- file_path
- generated_at
- report_version

---

## 10. Proposed API

The backend will expose REST endpoints.

### Accident Management

- `POST /api/accidents`
- `GET /api/accidents/{accident_id}`
- `PATCH /api/accidents/{accident_id}`
- `GET /api/accidents`

### Driver and Vehicle Management

- `POST /api/accidents/{accident_id}/drivers`
- `POST /api/accidents/{accident_id}/vehicles`
- `GET /api/accidents/{accident_id}/vehicles`

### Media Management

- `POST /api/accidents/{accident_id}/media`
- `GET /api/accidents/{accident_id}/media`
- `GET /api/media/{media_id}`

### Computer Vision

- `POST /api/media/{media_id}/analyze`
- `GET /api/jobs/{job_id}` — retrieve asynchronous analysis status and results
- `GET /api/media/{media_id}/analysis` — retrieve the latest analysis for a media item

### Report Generation

- `POST /api/accidents/{accident_id}/report`
- `GET /api/accidents/{accident_id}/report`

Long-running video and image analysis should be processed asynchronously.

The frontend should receive a job identifier and display the processing status.

---

## 11. MLOps Workflow

The project includes a reproducible machine learning workflow.

The proposed workflow is:

1. Dataset collection and validation
2. Data annotation
3. Dataset versioning with DVC
4. Model training and fine-tuning
5. Experiment tracking with MLflow
6. Model evaluation
7. Model registration
8. Controlled deployment
9. Inference monitoring
10. Model improvement using validated data

The application must not automatically retrain models using every uploaded accident image.

User-submitted media must not be reused for training without appropriate consent and a defined data governance process.

Monitoring may include:

- Inference latency
- API response time
- Processing failures
- Model confidence distribution
- Class distribution
- Input data drift
- Model performance on human-verified samples

A change in data distribution does not automatically prove that model accuracy has decreased. Performance must be evaluated using appropriate reference data.

---

## 12. Security and Privacy

The application may process personal and sensitive information, including vehicle registration numbers, faces, accident locations, insurance documents, and visual evidence.

The system should implement:

- Authentication
- Access control
- Secure file upload
- Input validation
- Encryption in transit
- Appropriate storage protection
- Restricted access to accident dossiers
- Consent for optional location collection
- Data retention and deletion policies
- Protection against unauthorized report access

Privacy and data protection requirements applicable in Morocco, including Law 09-08 and relevant CNDP obligations, must be reviewed before collecting real user data.

The project should use anonymized or appropriately authorized data for research and model training.

---

## 13. Development Roadmap

### Phase 1 — Project Foundation

- Create the repository
- Define the application architecture
- Set up the frontend
- Set up the backend
- Configure PostgreSQL
- Configure Docker Compose

### Phase 2 — Application Foundation

- Implement the accident dossier and safety-check workflow
- Add driver and vehicle information entry
- Add photo upload and media storage
- Generate a basic PDF report from user-declared information
- Define the asynchronous analysis-job API contract

### Phase 3 — Computer Vision

- Dataset exploration
- Dataset annotation
- Model training
- Model evaluation
- Detection and segmentation visualization
- Integrate an initial model version with the backend

### Phase 4 — CV-Enabled MVP

- Analysis orchestration
- User review of predictions
- Error reporting
- Improved report generation

The first complete MVP is reached when a user can submit a dossier, review preliminary Computer Vision results, and generate a report. A conversational assistant is optional and should not block this workflow.

### Phase 5 — MLOps and Deployment

- DVC integration
- MLflow integration
- Model registry
- Automated tests
- CI/CD pipeline
- Monitoring
- Final deployment

---

## 14. MVP Definition

The first complete, CV-enabled version should focus on a limited but end-to-end workflow. Earlier development milestones may deliver the documentation and reporting flow before model integration.

The MVP must allow a user to:

1. Create an accident dossier.
2. Enter accident, driver, and vehicle information.
3. Upload photos of visible damage.
4. Run the Computer Vision models.
5. Review detected components and damage.
6. Generate a preliminary PDF report.

Video analysis, advanced conversational assistance, repair cost estimation, and automatic vehicle recognition may be added later.

The project should prioritize a reliable end-to-end workflow over a large number of unfinished features.

---

## 15. Repository Structure

The proposed repository structure is:

```text
acciassist/
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── services/
│   │   ├── hooks/
│   │   └── types/
│   ├── public/
│   └── package.json
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   ├── database/
│   │   └── main.py
│   ├── tests/
│   └── requirements.txt
│
├── computer-vision/
│   ├── datasets/
│   │   └── raw/                  # Downloaded data; excluded from Git
│   ├── notebooks/
│   │   └── 01_syndcar_training.ipynb
│   ├── configs/
│   ├── src/
│   │   ├── preprocessing/
│   │   ├── training/
│   │   ├── evaluation/
│   │   ├── inference/
│   │   └── postprocessing/
│   ├── weights/
│   └── README.md
│
├── mlops/
│   ├── dvc/
│   ├── mlflow/
│   ├── pipelines/
│   └── monitoring/
│
├── docs/
│   ├── architecture.md
│   ├── api.md
│   ├── dataset.md
│   └── safety-and-privacy.md
│
├── docker-compose.yml
├── .env.example
├── .gitignore
└── README.md
```

Large datasets, model weights, accident photos, videos, training runs, and generated reports must not be committed directly to Git.

---

## 16. Expected Deliverables

The final project should include:

- Functional web application
- Backend REST API
- Database schema
- Media storage integration
- Damage-detection and vehicle-part-segmentation baseline experiments
- A separately licensed damage-mask dataset and damage-segmentation model for the later full objective
- Model evaluation report
- Annotated prediction examples
- PDF report generation
- Dockerized deployment
- Reproducible training workflow
- MLOps documentation
- Technical documentation
- Demonstration of the complete accident documentation workflow

---

## 17. Project Vision

ACCIASSIST aims to demonstrate how Computer Vision, intelligent application development, and MLOps can be combined into a practical system addressing a real-world problem.

The project's main contribution is not simply detecting damage in an image. It is integrating trained Computer Vision models into a complete, safety-conscious application that helps drivers organize accident information and visual evidence in a structured and accessible way.

**ACCIASSIST — Document the incident. Understand the visible damage. Organize the evidence.**