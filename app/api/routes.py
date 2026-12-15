from fastapi import APIRouter
from app.core.config import settings
from app.schemas.prediction import HealthResponse, SystemMetricsResponse
from system_monitor.monitor import SystemMonitor

router = APIRouter()
monitor = SystemMonitor()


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
