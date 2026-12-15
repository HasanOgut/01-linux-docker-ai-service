# Sorun Giderme Kılavuzu

## 1. `python3 -m venv venv` Sırasında `ensurepip is not available` Hatası
- **Neden:** Minimal Ubuntu kurulumlarında `venv` ve `ensurepip` modülleri ayrı sistem paketi olarak sunulur.
- **Çözüm:** Yarım kalan `venv` klasörünü silip kurulu Python sürümüne uygun paketi yükleyin:

      rm -rf venv
      sudo apt update && sudo apt install -y python3.14-venv
      python3 -m venv venv

## 2. Konteyner Başladıktan Hemen Sonra `curl` Boş Yanıt Dönüyor
- **Neden:** `docker run -d` komutu süreci başlattığı anda terminali serbest bırakır; ancak PyTorch ve MobileNetV3 ağırlıklarının belleğe yüklenmesi 2-3 saniye sürer.
- **Çözüm:** Konteynerin `healthcheck` kontrolünden geçmesini beklemek için `docker compose up -d --wait` komutunu kullanın.

## 3. Konteyner İçinden `SIGKILL` ile PID 1 Sonlandırılamıyor
- **Neden:** Linux çekirdeği, aynı PID isim alanı (*namespace*) içinden PID 1 sürecine gönderilen `SIGKILL` sinyallerini koruma amacıyla yok sayar; `docker kill` ise operatör müdahalesi sayıldığı için `restart: unless-stopped` politikasını tetiklemez.
- **Çözüm:** Sinyali üst PID isim alanından (ana makineden) sürecin host PID numarasına gönderin:

      kill -9 "$(docker inspect -f '{{.State.Pid}}' edge-ai-service)"

## 4. Volume (`reports/`) Yazma İzni Uyuşmazlığı
- **Neden:** Konteyner içindeki kullanıcı ile ana makinedeki kullanıcının Linux UID numaralarının farklı olması.
- **Çözüm:** `Dockerfile` içinde oluşturulan ilk kullanıcı (`appuser`) varsayılan olarak `UID 1000` alır ve ana makinedeki ilk masaüstü kullanıcısı (`UID 1000`) ile doğrudan eşleşir.
