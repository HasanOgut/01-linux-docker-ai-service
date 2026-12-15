from fastapi import APIRouter, File, HTTPException, UploadFile, status

from app.core.config import settings
from app.schemas.prediction import (
    HealthResponse,
    PredictionResponse,
    SystemMetricsResponse,
)
from app.services.inference import ImageClassifierService
from system_monitor.monitor import SystemMonitor

router = APIRouter()
monitor = SystemMonitor()
classifier = ImageClassifierService()


@router.get("/health", response_model=HealthResponse, tags=["System"])
def health_check() -> HealthResponse:
    """Servisin canlılık (liveness) durumunu döner."""
    return HealthResponse(
        status="healthy",
        service=settings.app_name,
        version=settings.app_version,
    )


@router.get("/system/metrics", response_model=SystemMetricsResponse, tags=["System"])
def get_system_metrics() -> dict:
    """Linux /proc üzerinden anlık donanım ve süreç metriklerini döner."""
    return monitor.collect_all()


@router.post("/predict", response_model=PredictionResponse, tags=["Inference"])
async def predict_image(file: UploadFile = File(...)) -> PredictionResponse:
    """Yüklenen görüntüyü doğrular ve MobileNetV3 ile sınıflandırır."""
    if file.content_type not in settings.allowed_mime_types:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail=f"Desteklenmeyen dosya türü: {file.content_type}. İzin verilenler: {settings.allowed_mime_types}",
        )

    contents = await file.read()
    if len(contents) > settings.max_upload_size_bytes:
        raise HTTPException(
            status_code=413,
            detail=f"Dosya boyutu çok büyük. Maksimum sınır: {settings.max_upload_size_bytes} bayt.",
        )

    try:
        result = classifier.predict(contents)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    return PredictionResponse(
        filename=file.filename or "unknown",
        content_type=file.content_type,
        image_size=result["image_size"],
        inference_time_ms=result["inference_time_ms"],
        predictions=result["predictions"],
    )
