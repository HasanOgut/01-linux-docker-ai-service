import io
import pytest
from PIL import Image

from app.services.inference import ImageClassifierService


@pytest.fixture(scope="module")
def classifier() -> ImageClassifierService:
    """Modeli test oturumu boyunca yalnızca bir kez yükler."""
    return ImageClassifierService()


def _create_image_bytes(mode: str = "RGB", size: tuple[int, int] = (256, 256), fmt: str = "JPEG") -> bytes:
    buf = io.BytesIO()
    color = 128 if mode == "L" else (60, 120, 180)
    Image.new(mode, size, color=color).save(buf, format=fmt)
    return buf.getvalue()


def test_predict_valid_rgb_image(classifier: ImageClassifierService) -> None:
    image_bytes = _create_image_bytes(mode="RGB", size=(320, 240), fmt="JPEG")
    result = classifier.predict(image_bytes)

    assert result["image_size"] == (320, 240)
    assert result["inference_time_ms"] > 0
    assert len(result["predictions"]) == 3
    for item in result["predictions"]:
        assert isinstance(item["label"], str)
        assert 0.0 <= item["confidence"] <= 1.0


def test_predict_converts_grayscale_and_rgba_images(classifier: ImageClassifierService) -> None:
    gray_bytes = _create_image_bytes(mode="L", size=(200, 200), fmt="PNG")
    rgba_bytes = _create_image_bytes(mode="RGBA", size=(200, 200), fmt="PNG")

    gray_result = classifier.predict(gray_bytes)
    rgba_result = classifier.predict(rgba_bytes)

    assert len(gray_result["predictions"]) == 3
    assert len(rgba_result["predictions"]) == 3


def test_reject_empty_or_corrupted_bytes(classifier: ImageClassifierService) -> None:
    with pytest.raises(ValueError, match="Boş dosya"):
        classifier.predict(b"")

    with pytest.raises(ValueError, match="Geçersiz veya bozuk"):
        classifier.predict(b"not-a-valid-image-stream")
