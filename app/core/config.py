import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    """Uygulama genelindeki yapılandırma ayarlarını ortam değişkenlerinden okur."""

    app_name: str = os.getenv("APP_NAME", "Edge AI Image Classification Service")
    app_version: str = os.getenv("APP_VERSION", "0.1.0")
    max_upload_size_bytes: int = int(os.getenv("MAX_UPLOAD_SIZE_BYTES", 5 * 1024 * 1024))  # 5 MB
    allowed_mime_types: tuple[str, ...] = ("image/jpeg", "image/png", "image/webp")
    top_k_predictions: int = int(os.getenv("TOP_K_PREDICTIONS", 3))


settings = Settings()
