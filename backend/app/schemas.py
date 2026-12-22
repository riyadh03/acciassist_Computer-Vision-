from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

ModelTask = Literal["damage_detection", "vehicle_part_segmentation"]


class ApiSchema(BaseModel):
    model_config = ConfigDict(extra="forbid")


class ModelVersionResponse(ApiSchema):
    id: UUID
    name: str = Field(min_length=1, max_length=100)
    task: ModelTask
    version: str = Field(min_length=1, max_length=64)
    sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    is_active: bool
    created_at: datetime


class ImageUploadResponse(ApiSchema):
    id: UUID
    filename: str = Field(min_length=1, max_length=255)
    content_type: Literal["image/jpeg", "image/png", "image/webp"]
    size_bytes: int = Field(gt=0)
    training_consent: bool = False


class AnalysisJobResponse(ApiSchema):
    id: UUID
    image_id: UUID
    model_version_id: UUID
    status: Literal["pending", "running", "succeeded", "failed"]
    failure_message: str | None = None
    created_at: datetime


class PredictionResponse(ApiSchema):
    class_name: str = Field(min_length=1, max_length=100)
    confidence: float = Field(ge=0, le=1)
    bounding_box: tuple[float, float, float, float] | None = None
    segmentation_polygon: list[tuple[float, float]] | None = Field(
        default=None, min_length=3
    )


class DatasetCandidateResponse(ApiSchema):
    id: UUID
    image_id: UUID
    status: Literal["pending_review", "approved", "rejected", "withdrawn"]
    training_consent: bool
    reviewed_at: datetime | None = None
