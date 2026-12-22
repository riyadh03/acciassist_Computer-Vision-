import os
from collections.abc import Mapping
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    database_url: str | None
    redis_url: str | None
    minio_endpoint: str | None
    minio_root_user: str | None
    minio_root_password: str | None

    @classmethod
    def from_environment(
        cls, environ: Mapping[str, str] | None = None
    ) -> "Settings":
        source = os.environ if environ is None else environ

        def read(name: str) -> str | None:
            value = source.get(name, "").strip()
            return value or None

        return cls(
            database_url=read("DATABASE_URL"),
            redis_url=read("REDIS_URL"),
            minio_endpoint=read("MINIO_ENDPOINT"),
            minio_root_user=read("MINIO_ROOT_USER"),
            minio_root_password=read("MINIO_ROOT_PASSWORD"),
        )
