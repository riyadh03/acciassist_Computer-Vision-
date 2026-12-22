from fastapi import FastAPI

from app.api.router import api_router
from app.core.config import Settings

app = FastAPI(
    title="ACCIASSIST API",
    description="API de base pour le prototype ACCIASSIST.",
    version="0.1.0",
)
app.state.settings = Settings.from_environment()

app.include_router(api_router, prefix="/api")
