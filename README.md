# 01 — Linux System Administration & Containerized AI Service

Linux `/proc` sanal dosya sistemi üzerinden donanım/süreç metriklerini toplayan ve **FastAPI + MobileNetV3** ile görüntü sınıflandırma yapan konteynerize mikroservis.

## Özellikler
- **Sıfır Bağımlılıklı Linux Sistem Monitörü (`system_monitor/`):** `/proc/stat`, `/proc/meminfo`, `/proc/net/dev` ve `/proc/[PID]/status` dosyalarını okuyarak anlık CPU, RAM, disk, ağ ve süreç telemetrisi üretir.
- **Görüntü Sınıflandırma REST API (`app/`):** Yüklenen görüntüleri MIME türü (`415`), boyut sınırı (`413`) ve dosya bütünlüğü (`400`) kontrollerinden geçirir; CPU üzerinde **MobileNetV3-Small** ile çıkarım yapar.
- **Docker & Compose Dağıtımı:** Root olmayan kullanıcı (`appuser`), gömülü model ağırlıkları (`TORCH_HOME`), kalıcı rapor hacmi (*bind mount*) ve sağlık kontrolü (`healthcheck`) ile paketlenmiştir.

## Hızlı Başlangıç (Docker Compose)

    docker compose up -d --wait
    docker compose ps

## API Uç Noktaları

| Metot | Yol | Açıklama |
| :--- | :--- | :--- |
| `GET` | `/health` | Servis canlılık (*liveness*) kontrolü |
| `GET` | `/system/metrics` | Linux `/proc` tabanlı anlık donanım ve süreç raporu |
| `POST` | `/predict` | Görüntü yükleme (`multipart/form-data`) ve MobileNetV3 tahmini |

## Örnek İstekler

    curl -s http://localhost:8000/health | python3 -m json.tool
    curl -s http://localhost:8000/system/metrics | python3 -m json.tool
    curl -s -X POST http://localhost:8000/predict -F "file=@ornek.jpg;type=image/jpeg" | python3 -m json.tool

## Yerel Geliştirme ve Otomatik Testler

    python3 -m venv venv
    source venv/bin/activate
    pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
    pip install -r requirements.txt
    python -m pytest -v
