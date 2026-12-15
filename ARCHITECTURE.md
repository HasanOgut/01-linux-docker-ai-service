# Sistem Mimarisi (`01-linux-docker-ai-service`)

## 1. Katmanlı Yazılım Yapısı (Separation of Concerns)

- **`app/core/config.py`:** Uygulama ayarlarını (`MAX_UPLOAD_SIZE_BYTES`, `TOP_K_PREDICTIONS`, `APP_VERSION`) ortam değişkenlerinden okur.
- **`app/schemas/prediction.py`:** Pydantic modelleri ile HTTP istek/yanıt veri sözleşmelerini doğrular.
- **`app/services/inference.py`:** HTTP katmanından bağımsız olarak görüntü doğrulama (`Image.verify()`), RGB kanal sabitleme ve PyTorch (`torch.inference_mode()`) çıkarımını yürütür. İleride Jetson Orin Nano üzerinde TensorRT motoruna geçişte yalnızca bu katman güncellenir.
- **`app/api/routes.py`:** HTTP yönlendirme, MIME/boyut kapı kontrolleri ve hata durum kodlarını (`400`, `413`, `415`) yönetir.
- **`system_monitor/monitor.py`:** Harici kütüphane kullanmadan Linux çekirdeğinin `/proc` sanal dosya sisteminden telemetri toplar.

## 2. İstek Yaşam Döngüsü (`POST /predict`)

1. **Uvicorn (ASGI):** TCP `8000` portundan gelen HTTP isteğini karşılar.
2. **Kapı Kontrolü:** `Content-Type` (`image/jpeg`, `image/png`, `image/webp`) ve maksimum dosya boyutu (`5 MB`) doğrulanır.
3. **Bütünlük ve Ön İşleme:** Pillow ile bozuk bayt akışları elenir, görüntü `RGB` formatına dönüştürülür ve `224x224` boyutunda normalize edilmiş tensöre `(1, 3, 224, 224)` çevrilir.
4. **Çıkarım:** `MobileNetV3-Small` modeli gradyan hesaplaması kapalı modda çalıştırılır ve en yüksek olasılıklı 3 sınıf JSON olarak döndürülür.

## 3. Konteyner İzolasyonu ve Güvenlik

- **İmaj Optimizasyonu:** `.dockerignore` ile yerel `venv/` ve `.git/` dizinleri derleme bağlamı dışında tutulur. Model ağırlıkları derleme anında `/app/models` dizinine indirilerek çalışma anında internet bağımlılığı kaldırılır.
- **En Az Ayrıcalık İlkesi:** Uygulama konteyner içinde `root` yerine `appuser` (`UID 1000`) kullanıcısı ile çalışır.
- **Kalıcılık ve Dayanıklılık:** `./system_monitor/reports` dizini *bind mount* ile bağlanır; `healthcheck` ve `restart: unless-stopped` ile servis sürekliliği sağlanır.
