"""Settings should switch to /tmp storage on Vercel unless overridden."""
from app.config import Settings


def test_vercel_without_overrides_uses_tmp_storage(monkeypatch):
    monkeypatch.setenv("VERCEL", "1")
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.delenv("UPLOAD_DIR", raising=False)

    settings = Settings()

    assert settings.database_url == "sqlite:////tmp/teestaguard.db"
    assert settings.upload_dir == "/tmp/uploads"


def test_vercel_with_explicit_database_url_is_respected(monkeypatch):
    monkeypatch.setenv("VERCEL", "1")
    monkeypatch.setenv("DATABASE_URL", "postgresql://example/db")
    monkeypatch.setenv("UPLOAD_DIR", "./uploads")

    settings = Settings()

    assert settings.database_url == "postgresql://example/db"
    assert settings.upload_dir == "./uploads"


def test_without_vercel_local_defaults_are_unchanged(monkeypatch):
    monkeypatch.delenv("VERCEL", raising=False)
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.delenv("UPLOAD_DIR", raising=False)

    settings = Settings()

    assert settings.database_url == "sqlite:///./teestaguard.db"
    assert settings.upload_dir == "./uploads"
