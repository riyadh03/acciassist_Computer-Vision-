# ACCIASSIST Backend Sprints

## Goal

Build the backend in small, reviewable increments so it can register trained
Computer Vision models, analyze uploaded images, and retain only approved images
for future dataset work. The current backend is a FastAPI health-check starter;
the training notebook produces two distinct YOLO tasks: damage detection and
vehicle-part segmentation.

**Important:** collecting an image does not make it training-ready. Never
automatically train on submitted images. Training reuse requires an explicit
consent and retention policy, review, and suitable labels. Keep original
uploads immutable and keep model weights, user images, and training runs out
of Git.

Sprint lengths are intentionally left open until the team agrees on capacity.
Complete and review each sprint before starting the next.

## Sprint 1 — Backend foundation and API contracts

**Outcome:** a predictable API structure and local backend workflow.

**Progress:** Backend environment settings and initial response schemas are
implemented with focused tests. Request validation and error-envelope
integration remains open until request endpoints are introduced.

- Establish backend configuration and environment-variable handling.
- Define the initial API contracts for model versions, image uploads,
  analysis jobs, predictions, and dataset-candidate review.
- Add consistent request validation and API error responses.
- Keep the existing health endpoint working and document how to run backend
  tests.

**Done when:** API contract tests cover valid and invalid requests, and the
backend tests pass without requiring external services.

**Commit boundary:** backend configuration, API schemas/routes, and their
focused tests only.

## Sprint 2 — Model artifact registration

**Outcome:** an authorized operator can register and activate a trusted model
version without committing weights to the repository.

- Decide and document the local-development and deployment storage locations
  for model artifacts.
- Support the two explicit model tasks independently: damage detection and
  vehicle-part segmentation.
- Record model name, task, version, checksum, upload time, and artifact
  location.
- Add upload limits, access control, and clear errors for unsupported or
  invalid artifacts; never silently replace the active model.

**Done when:** a model can be registered, listed, activated, and retrieved by
version, with tests for rejected files and missing artifacts.

**Commit boundary:** model metadata, artifact storage integration, endpoints,
and tests.

## Sprint 3 — Image intake and private storage

**Outcome:** clients can submit images for analysis while originals and
metadata are stored safely.

- Validate image type, size, and decodability; generate server-controlled
  object names.
- Store originals in private object storage and persist metadata separately.
- Record consent and retention state independently from image bytes.
- Do not overwrite or transform the original; keep derived files separate.

**Done when:** accepted images can be retrieved through controlled backend
access, invalid uploads are rejected, and metadata points to the stored
original.

**Commit boundary:** upload schemas/routes, storage adapter, persistence
changes, and tests.

## Sprint 4 — Asynchronous model inference

**Outcome:** an uploaded image can be analyzed by a selected active model and
the client can retrieve its status and result.

- Add a background worker and queue so inference does not block API requests.
- Load the configured model version and run inference on a derived working
copy of the image.
- Persist job status, model version, typed predictions, and failure details.
- Store annotated images or masks as derived objects; preserve prediction
provenance and do not treat output as a human decision.

**Done when:** an end-to-end test submits an image, observes job completion,
and retrieves structured predictions plus any derived visualization.

**Commit boundary:** inference interface, worker, job/result endpoints, and
focused tests.

## Sprint 5 — Reviewed dataset candidates

**Outcome:** explicitly approved images can be prepared for later dataset
curation without triggering automatic training.

- Add a review state and explicit consent/eligibility checks before an image
  can become a dataset candidate.
- Track labels, reviewer action, source image, model version, and provenance.
- Provide a controlled export in the format selected for the training
  pipeline; exclude unreviewed, withdrawn, or ineligible images.
- Define deletion and retention behavior before accepting real user data.

**Done when:** only eligible, reviewed examples appear in an export, and
withdrawn or unreviewed examples are excluded by tests.

**Commit boundary:** review workflow, export service, retention behavior, and
tests.

## Sprint 6 — End-to-end integration and operational readiness

**Outcome:** the frontend can use the backend workflow and the local
development stack can be run and checked consistently.

- Connect the frontend to upload, job status, and prediction endpoints.
- Add integration coverage for the API, database, queue, and object storage.
- Document model installation/activation, required environment settings, and
  local startup.
- Add structured logs and operational health checks without logging image
  contents or sensitive data.

**Done when:** the documented local workflow can upload an image, analyze it,
show results, and preserve an eligible reviewed dataset candidate; relevant
tests pass.

**Commit boundary:** frontend wiring, deployment/configuration changes, and
integration tests.

## Delivery and Git workflow

- Keep each sprint's changes isolated; do not stage or commit unrelated
  existing work.
- Before each commit, review the exact changed-file list and run the focused
  tests for that increment.
- Use a separate commit per completed sprint or independently reviewable
  backend slice. Push only the reviewed commit(s), not the entire worktree.
- Never add model weights, datasets, user images, credentials, or generated
  training outputs to Git.

## Current starting point

- Implemented: FastAPI application and `/api/health`.
- Present in the repo: PostgreSQL, Redis, and MinIO services in Docker Compose;
  they are not yet wired to backend code.
- Training outputs: the notebook's damage-detection and vehicle-part
  segmentation checkpoints; neither is currently loaded by the API.
- Not yet implemented: model registry/upload, image upload, inference worker,
  prediction persistence, and reviewed dataset export.

See [the architecture notes](docs/architecture.md) for the current system
boundaries and training-data limitations.
