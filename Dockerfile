FROM python:3.12-slim

# .pyc dosyalarını engelle, logları tamponlamadan anında yaz ve Torch önbelleğini /app/models altına al
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    TORCH_HOME=/app/models

WORKDIR /app

# Bağımlılıkları önce kur (Docker katman önbelleğinden yararlanmak için)
COPY requirements.txt .

RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir torch torchvision --index-url https://download.pytorch.org/whl/cpu && \
    pip install --no-cache-dir -r requirements.txt

# Model ağırlıklarını imaj içine göm (çalışma anında internet bağımlılığını kaldırır)
RUN python -c "from torchvision.models import MobileNet_V3_Small_Weights, mobilenet_v3_small; mobilenet_v3_small(weights=MobileNet_V3_Small_Weights.DEFAULT)"

# Uygulama kodlarını ve dizinleri kopyala
COPY app/ ./app/
COPY system_monitor/ ./system_monitor/
COPY models/ ./models/

# Güvenlik: Root olmayan kullanıcı oluştur ve /app yetkisini devret
RUN useradd --create-home --shell /bin/bash appuser && \
    chown -R appuser:appuser /app

USER appuser

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
