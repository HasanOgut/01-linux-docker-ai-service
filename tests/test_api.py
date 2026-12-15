import io
from fastapi.testclient import TestClient
from PIL import Image

from app.core.config import Settings
from app.main import app

client = TestClient(app)


def _sample_png_bytes() -> bytes:
    buf = io.BytesIO()
    Image.new("RGB", (224, 224), color=(100, 150, 200)).save(buf, format="PNG")
    return buf.getvalue()


def test_health_endpoint() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "healthy"
    assert "version" in body


def test_system_metrics_endpoint() -> None:
    response = client.get("/system/metrics")
    assert response.status_code == 200
    body = response.json()
    assert body["architecture"] == "x86_64"
    assert "cpu" in body and "memory" in body and "disk" in body


def test_predict_endpoint_success() -> None:
    files = {"file": ("test.png", _sample_png_bytes(), "image/png")}
    response = client.post("/predict", files=files)
    assert response.status_code == 200
    body = response.json()
    assert body["filename"] == "test.png"
    assert body["image_size"] == [224, 224]
    assert len(body["predictions"]) == 3


def test_predict_rejects_unsupported_mime_type() -> None:
    files = {"file": ("notes.txt", b"hello world", "text/plain")}
    response = client.post("/predict", files=files)
    assert response.status_code == 415


def test_predict_rejects_corrupted_image() -> None:
    files = {"file": ("broken.jpg", b"corrupted-data", "image/jpeg")}
    response = client.post("/predict", files=files)
    assert response.status_code == 400


def test_predict_rejects_oversized_file(monkeypatch) -> None:
    monkeypatch.setattr("app.api.routes.settings", Settings(max_upload_size_bytes=50))
    files = {"file": ("large.png", _sample_png_bytes(), "image/png")}
    response = client.post("/predict", files=files)
    assert response.status_code == 413
