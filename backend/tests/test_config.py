from app.core.config import Settings


def test_settings_load_compose_environment_variables() -> None:
    settings = Settings.from_environment(
        {
            "DATABASE_URL": "postgresql://db",
            "REDIS_URL": "redis://cache",
            "MINIO_ENDPOINT": "storage:9000",
            "MINIO_ROOT_USER": "test-user",
            "MINIO_ROOT_PASSWORD": "test-password",
        }
    )

    assert settings.database_url == "postgresql://db"
    assert settings.redis_url == "redis://cache"
    assert settings.minio_endpoint == "storage:9000"
    assert settings.minio_root_user == "test-user"
    assert settings.minio_root_password == "test-password"


def test_settings_allow_unconfigured_services_for_standalone_api_tests() -> None:
    settings = Settings.from_environment({})

    assert settings.database_url is None
    assert settings.redis_url is None
    assert settings.minio_endpoint is None
    assert settings.minio_root_user is None
    assert settings.minio_root_password is None
