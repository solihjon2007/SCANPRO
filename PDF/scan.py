from fastapi import APIRouter, UploadFile, File, HTTPException, Form
from fastapi.responses import FileResponse
from typing import Optional
import json
import os

from enhancer import enhancer, EnhanceSettings
from pdf_service import pdf_generator
from database import get_connection

router = APIRouter()

ALLOWED_TYPES = {"image/jpeg", "image/png", "image/webp", "image/bmp", "image/tiff"}
MAX_FILE_SIZE = 20 * 1024 * 1024  # 20 MB


@router.post("/enhance", summary="Rasmni yaxshilash")
async def enhance_image(
    file: UploadFile = File(...),
    preset: Optional[str] = Form(None),
    brightness: float = Form(1.1),
    contrast: float = Form(1.3),
    sharpness: float = Form(2.0),
    noise_reduce: bool = Form(True),
    grayscale: bool = Form(False),
    shadow_remove: bool = Form(True),
):
    """
    Rasmni yuklash va yaxshilash. Yaxshilangan rasmni qaytaradi.
    """
    # Fayl turi tekshirish
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(status_code=400, detail=f"Fayl turi qo'llab-quvvatlanmaydi: {file.content_type}")

    image_bytes = await file.read()

    # Hajm tekshirish
    if len(image_bytes) > MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="Fayl hajmi 20MB dan oshmasligi kerak")

    # Settings
    if preset:
        settings = EnhanceSettings.from_preset(preset)
    else:
        settings = EnhanceSettings(
            brightness=brightness,
            contrast=contrast,
            sharpness=sharpness,
            noise_reduce=noise_reduce,
            grayscale=grayscale,
            shadow_remove=shadow_remove,
        )

    enhanced = enhancer.enhance(image_bytes, settings)
    info = enhancer.get_image_info(enhanced)

    return {
        "success": True,
        "info": info,
        "message": "Rasm muvaffaqiyatli yaxshilandi"
    }


@router.post("/export", summary="Rasmlarni PDF ga aylantirish")
async def export_to_pdf(
    files: list[UploadFile] = File(...),
    preset: Optional[str] = Form("auto"),
    brightness: float = Form(1.1),
    contrast: float = Form(1.3),
    sharpness: float = Form(2.0),
    noise_reduce: bool = Form(True),
    grayscale: bool = Form(False),
    shadow_remove: bool = Form(True),
):
    """
    Bir yoki bir nechta rasmni yuklash → yaxshilash → PDF yaratish.
    """
    if not files:
        raise HTTPException(status_code=400, detail="Hech qanday fayl yuborilmadi")

    # Settings
    if preset:
        settings = EnhanceSettings.from_preset(preset)
    else:
        settings = EnhanceSettings(
            brightness=brightness,
            contrast=contrast,
            sharpness=sharpness,
            noise_reduce=noise_reduce,
            grayscale=grayscale,
            shadow_remove=shadow_remove,
        )

    enhanced_images = []
    original_name = files[0].filename

    for file in files:
        if file.content_type not in ALLOWED_TYPES:
            raise HTTPException(status_code=400, detail=f"'{file.filename}' fayl turi qo'llab-quvvatlanmaydi")

        img_bytes = await file.read()
        if len(img_bytes) > MAX_FILE_SIZE:
            raise HTTPException(status_code=400, detail=f"'{file.filename}' hajmi 20MB dan oshib ketdi")

        enhanced = enhancer.enhance(img_bytes, settings)
        enhanced_images.append(enhanced)

    # PDF yaratish
    pdf_path, pdf_filename = pdf_generator.images_to_pdf(enhanced_images)
    file_size = pdf_generator.get_file_size(pdf_path)

    # Tarixga saqlash
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO scans (filename, original, pdf_path, page_count, file_size, settings)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        pdf_filename,
        original_name,
        pdf_path,
        len(enhanced_images),
        file_size,
        json.dumps({
            "preset": preset,
            "brightness": brightness,
            "contrast": contrast,
            "sharpness": sharpness,
            "grayscale": grayscale,
        })
    ))
    scan_id = cursor.lastrowid
    conn.commit()
    conn.close()

    return {
        "success": True,
        "scan_id": scan_id,
        "pdf_filename": pdf_filename,
        "pdf_url": f"/pdfs/{pdf_filename}",
        "page_count": len(enhanced_images),
        "file_size_kb": round(file_size / 1024, 1),
        "message": f"{len(enhanced_images)} sahifali PDF yaratildi"
    }


@router.get("/download/{filename}", summary="PDF yuklab olish")
async def download_pdf(filename: str):
    """PDF faylni yuklab olish"""
    filepath = os.path.join("pdfs", filename)
    if not os.path.exists(filepath):
        raise HTTPException(status_code=404, detail="PDF topilmadi")

    return FileResponse(
        filepath,
        media_type="application/pdf",
        filename=filename,
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )
