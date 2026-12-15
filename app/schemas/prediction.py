from typing import Any
from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    status: str = Field(..., examples=["healthy"])
    service: str
    version: str


class SystemMetricsResponse(BaseModel):
    timestamp_utc: str
    hostname: str
    architecture: str
    cpu: dict[str, Any]
    memory: dict[str, Any]
    disk: dict[str, Any]
    top_processes_by_ram: list[dict[str, Any]]
    network_interfaces: list[dict[str, Any]]


class PredictionItem(BaseModel):
    label: str
    confidence: float = Field(..., ge=0.0, le=1.0)


class PredictionResponse(BaseModel):
    filename: str
    content_type: str
    image_size: tuple[int, int]
    inference_time_ms: float
    predictions: list[PredictionItem]
