from datetime import datetime, timezone
from uuid import UUID

import pytest
from pydantic import ValidationError

from app.schemas import (
    AnalysisJobResponse,
    DatasetCandidateResponse,
    ImageUploadResponse,
    ModelVersionResponse,
    PredictionResponse,
)


def test_model_version_contract_accepts_supported_tasks_and_sha256() -> None:
    model = ModelVersionResponse.model_validate(
        {
            "id": "00000000-0000-0000-0000-000000000001",
            "name": "damage-detector",
            "task": "damage_detection",
            "version": "1.0.0",
            "sha256": "a" * 64,
            "is_active": True,
            "created_at": "2026-01-01T00:00:00Z",
        }
    )

    assert model.task == "damage_detection"
    assert model.sha256 == "a" * 64


def test_model_version_contract_rejects_unknown_task_and_malformed_checksum() -> None:
    with pytest.raises(ValidationError):
        ModelVersionResponse.model_validate(
            {
                "id": "00000000-0000-0000-0000-000000000001",
                "name": "unsupported",
                "task": "damage_segmentation",
                "version": "1",
                "sha256": "not-a-checksum",
                "is_active": False,
                "created_at": "2026-01-01T00:00:00Z",
            }
        )


def test_image_upload_contract_defaults_training_consent_to_false() -> None:
    image = ImageUploadResponse.model_validate(
        {
            "id": "00000000-0000-0000-0000-000000000002",
            "filename": "damage.jpg",
            "content_type": "image/jpeg",
            "size_bytes": 2048,
        }
    )

    assert image.training_consent is False


def test_prediction_contract_rejects_confidence_outside_zero_to_one() -> None:
    with pytest.raises(ValidationError):
        PredictionResponse(class_name="scratch", confidence=1.2)


def test_job_and_dataset_candidate_contracts_validate_status_and_ids() -> None:
    created_at = datetime(2026, 1, 1, tzinfo=timezone.utc)
    job = AnalysisJobResponse(
        id=UUID("00000000-0000-0000-0000-000000000003"),
        image_id=UUID("00000000-0000-0000-0000-000000000002"),
        model_version_id=UUID("00000000-0000-0000-0000-000000000001"),
        status="pending",
        created_at=created_at,
    )
    candidate = DatasetCandidateResponse(
        id=UUID("00000000-0000-0000-0000-000000000004"),
        image_id=job.image_id,
        status="pending_review",
        training_consent=False,
    )

    assert job.status == "pending"
    assert candidate.reviewed_at is None


def test_api_schemas_reject_unexpected_fields() -> None:
    with pytest.raises(ValidationError):
        ImageUploadResponse(
            id="00000000-0000-0000-0000-000000000002",
            filename="damage.jpg",
            content_type="image/jpeg",
            size_bytes=2048,
            unexpected="value",
        )
