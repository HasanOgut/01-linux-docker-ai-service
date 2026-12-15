import io
import time
from typing import Any

import torch
import torch.nn.functional as F
from PIL import Image, UnidentifiedImageError
from torchvision.models import MobileNet_V3_Small_Weights, mobilenet_v3_small

from app.core.config import settings


class ImageClassifierService:
    """MobileNetV3-Small modelini yükler ve doğrulanmış görüntüler üzerinde çıkarım yapar."""

    def __init__(self) -> None:
        self.device = torch.device("cpu")
        self.weights = MobileNet_V3_Small_Weights.DEFAULT
        self.categories: list[str] = self.weights.meta["categories"]
        self.preprocess = self.weights.transforms()

        self.model = mobilenet_v3_small(weights=self.weights)
        self.model.to(self.device)
        self.model.eval()

    @staticmethod
    def validate_and_load_image(image_bytes: bytes) -> Image.Image:
        """Ham bayt dizisinin geçerli bir görüntü olduğunu doğrular ve RGB formatına çevirir."""
        if not image_bytes:
            raise ValueError("Boş dosya gönderildi.")

        try:
            with Image.open(io.BytesIO(image_bytes)) as img_check:
                img_check.verify()

            # verify() dosya işaretçisini tükettiği için görüntüyü yeniden açıyoruz
            img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
            return img
        except (UnidentifiedImageError, OSError) as exc:
            raise ValueError("Geçersiz veya bozuk görüntü dosyası.") from exc

    def predict(self, image_bytes: bytes) -> dict[str, Any]:
        """Görüntüyü ön işlemeden geçirir ve en yüksek olasılıklı K sınıfı döner."""
        image = self.validate_and_load_image(image_bytes)
        original_size = image.size  # (width, height)

        input_tensor = self.preprocess(image).unsqueeze(0).to(self.device)

        start_time = time.perf_counter()
        with torch.inference_mode():
            logits = self.model(input_tensor)
            probabilities = F.softmax(logits[0], dim=0)
            top_probs, top_indices = torch.topk(probabilities, k=settings.top_k_predictions)
        elapsed_ms = round((time.perf_counter() - start_time) * 1000.0, 2)

        predictions = [
            {
                "label": self.categories[idx.item()],
                "confidence": round(prob.item(), 4),
            }
            for prob, idx in zip(top_probs, top_indices)
        ]

        return {
            "image_size": original_size,
            "inference_time_ms": elapsed_ms,
            "predictions": predictions,
        }
