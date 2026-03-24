from PIL import Image
import io
import os
import uuid
from datetime import datetime


class PDFGenerator:

    def images_to_pdf(self, images_bytes: list[bytes], output_dir: str = "pdfs") -> tuple[str, str]:
        """
        Bir yoki bir nechta rasmni PDF ga aylantirish.
        Returns: (file_path, filename)
        """
        os.makedirs(output_dir, exist_ok=True)

        filename = f"scan_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:6]}.pdf"
        filepath = os.path.join(output_dir, filename)

        pil_images = []
        for img_bytes in images_bytes:
            img = Image.open(io.BytesIO(img_bytes)).convert("RGB")
            pil_images.append(img)

        if not pil_images:
            raise ValueError("Hech qanday rasm berilmadi")

        # Birinchi rasm, qolganlarini append qilish
        first = pil_images[0]
        rest = pil_images[1:] if len(pil_images) > 1 else []

        first.save(
            filepath,
            format="PDF",
            save_all=True,
            append_images=rest,
            resolution=200,
            quality=95
        )

        return filepath, filename

    def get_file_size(self, filepath: str) -> int:
        """Fayl hajmini bytes da qaytarish"""
        return os.path.getsize(filepath) if os.path.exists(filepath) else 0


# Global instance
pdf_generator = PDFGenerator()
