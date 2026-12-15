from fastapi import FastAPI
from app.api.routes import router
from app.core.config import settings

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Linux üzerinde çalışan konteynerize görüntü sınıflandırma ve sistem izleme servisi.",
)

app.include_router(router)
