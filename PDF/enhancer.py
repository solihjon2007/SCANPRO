from PIL import Image, ImageEnhance, ImageFilter, ImageOps
import numpy as np
import io
from dataclasses import dataclass
from typing import Optional


@dataclass
class EnhanceSettings:
    brightness: float = 1.1        # 0.5 – 2.0
    contrast: float = 1.3          # 0.5 – 2.5
    sharpness: float = 2.0         # 0.0 – 5.0
    noise_reduce: bool = True
    grayscale: bool = False
    shadow_remove: bool = True
    preset: Optional[str] = None   # "auto" | "document" | "photo" | "bw"

    @classmethod
    def from_preset(cls, preset: str) -> "EnhanceSettings":
        presets = {
            "auto":     cls(brightness=1.1,  contrast=1.3, sharpness=2.0,  noise_reduce=True,  grayscale=False, shadow_remove=True),
            "document": cls(brightness=1.2,  contrast=1.6, sharpness=3.0,  noise_reduce=True,  grayscale=True,  shadow_remove=True),
            "photo":    cls(brightness=1.05, contrast=1.1, sharpness=1.5,  noise_reduce=False, grayscale=False, shadow_remove=False),
            "bw":       cls(brightness=1.15, contrast=1.8, sharpness=2.5,  noise_reduce=True,  grayscale=True,  shadow_remove=True),
        }
        return presets.get(preset, cls())


class ImageEnhancer:

    def enhance(self, image_bytes: bytes, settings: EnhanceSettings) -> bytes:
        """Rasmni qayta ishlash va yaxshilash"""
        img = Image.open(io.BytesIO(image_bytes)).convert("RGB")

        # 1. Shadow removal (soya olib tashlash)
        if settings.shadow_remove:
            img = self._remove_shadow(img)

        # 2. Grayscale (kulrang rejim)
        if settings.grayscale:
            img = ImageOps.grayscale(img).convert("RGB")

        # 3. Brightness (yorqinlik)
        img = ImageEnhance.Brightness(img).enhance(settings.brightness)

        # 4. Contrast (kontrast)
        img = ImageEnhance.Contrast(img).enhance(settings.contrast)

        # 5. Sharpness (aniqlik)
        img = ImageEnhance.Sharpness(img).enhance(settings.sharpness)

        # 6. Noise reduction (shovqin kamaytirish)
        if settings.noise_reduce:
            img = self._reduce_noise(img)

        # Natijani bytes ga o'girish
        output = io.BytesIO()
        img.save(output, format="JPEG", quality=95, optimize=True)
        return output.getvalue()

    def _remove_shadow(self, img: Image.Image) -> Image.Image:
        """Soyalarni olib tashlash: background normalizatsiyasi"""
        arr = np.array(img, dtype=np.float32)

        # Har bir kanal uchun minimum subtract
        for c in range(3):
            channel = arr[:, :, c]
            min_val = np.percentile(channel, 2)  # 2% percentile
            arr[:, :, c] = np.clip(channel - min_val * 0.5, 0, 255)

        return Image.fromarray(arr.astype(np.uint8))

    def _reduce_noise(self, img: Image.Image) -> Image.Image:
        """Median filter bilan shovqinni kamaytirish"""
        return img.filter(ImageFilter.MedianFilter(size=3))

    def get_image_info(self, image_bytes: bytes) -> dict:
        """Rasm haqida ma'lumot"""
        img = Image.open(io.BytesIO(image_bytes))
        return {
            "width": img.width,
            "height": img.height,
            "mode": img.mode,
            "format": img.format,
            "size_kb": round(len(image_bytes) / 1024, 1)
        }


# Global instance
enhancer = ImageEnhancer()
