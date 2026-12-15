from typing import Literal, TypedDict

from fastapi import APIRouter

router = APIRouter(tags=["health"])


class HealthResponse(TypedDict):
    status: Literal["ok"]
    service: Literal["api"]


@router.get("/health", response_model=HealthResponse)
def get_health() -> HealthResponse:
    return {"status": "ok", "service": "api"}
