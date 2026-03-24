from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import FileResponse
import os

from database import get_connection

router = APIRouter()


@router.get("/", summary="Barcha skanlar tarixi")
def get_history(
    page: int = Query(1, ge=1, description="Sahifa raqami"),
    limit: int = Query(10, ge=1, le=50, description="Har sahifada nechta"),
    search: str = Query(None, description="Fayl nomi bo'yicha qidirish"),
):
    """
    Barcha skan qilingan PDFlar tarixini qaytaradi.
    Sahifalash va qidirish imkoniyati mavjud.
    """
    conn = get_connection()
    cursor = conn.cursor()

    offset = (page - 1) * limit

    if search:
        cursor.execute("""
            SELECT * FROM scans
            WHERE original LIKE ?
            ORDER BY created_at DESC
            LIMIT ? OFFSET ?
        """, (f"%{search}%", limit, offset))
        cursor.execute("SELECT COUNT(*) FROM scans WHERE original LIKE ?", (f"%{search}%",))
    else:
        cursor.execute("""
            SELECT * FROM scans
            ORDER BY created_at DESC
            LIMIT ? OFFSET ?
        """, (limit, offset))
        cursor.execute("SELECT COUNT(*) FROM scans")

    total = cursor.fetchone()[0]

    cursor.execute("""
        SELECT * FROM scans
        ORDER BY created_at DESC
        LIMIT ? OFFSET ?
    """ if not search else """
        SELECT * FROM scans WHERE original LIKE ?
        ORDER BY created_at DESC LIMIT ? OFFSET ?
    """, ((limit, offset) if not search else (f"%{search}%", limit, offset)))

    rows = cursor.fetchall()
    conn.close()

    scans = []
    for row in rows:
        pdf_exists = os.path.exists(row["pdf_path"])
        scans.append({
            "id":           row["id"],
            "filename":     row["filename"],
            "original":     row["original"],
            "pdf_url":      f"/pdfs/{row['filename']}" if pdf_exists else None,
            "page_count":   row["page_count"],
            "file_size_kb": round((row["file_size"] or 0) / 1024, 1),
            "created_at":   row["created_at"],
            "available":    pdf_exists,
        })

    return {
        "total":    total,
        "page":     page,
        "limit":    limit,
        "pages":    (total + limit - 1) // limit,
        "scans":    scans,
    }


@router.get("/{scan_id}", summary="Bitta skan ma'lumoti")
def get_scan(scan_id: int):
    """ID bo'yicha bitta skan haqida to'liq ma'lumot"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM scans WHERE id = ?", (scan_id,))
    row = cursor.fetchone()
    conn.close()

    if not row:
        raise HTTPException(status_code=404, detail=f"Skan #{scan_id} topilmadi")

    pdf_exists = os.path.exists(row["pdf_path"])

    return {
        "id":           row["id"],
        "filename":     row["filename"],
        "original":     row["original"],
        "pdf_url":      f"/pdfs/{row['filename']}" if pdf_exists else None,
        "page_count":   row["page_count"],
        "file_size_kb": round((row["file_size"] or 0) / 1024, 1),
        "settings":     row["settings"],
        "created_at":   row["created_at"],
        "available":    pdf_exists,
    }


@router.delete("/{scan_id}", summary="Skanni o'chirish")
def delete_scan(scan_id: int):
    """Skan tarixdan o'chirish (PDF fayl ham o'chadi)"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM scans WHERE id = ?", (scan_id,))
    row = cursor.fetchone()

    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail=f"Skan #{scan_id} topilmadi")

    # PDF faylni o'chirish
    if os.path.exists(row["pdf_path"]):
        os.remove(row["pdf_path"])

    cursor.execute("DELETE FROM scans WHERE id = ?", (scan_id,))
    conn.commit()
    conn.close()

    return {"success": True, "message": f"Skan #{scan_id} o'chirildi"}


@router.delete("/", summary="Barcha tarixni tozalash")
def clear_history():
    """Barcha skanlar tarixi va PDF fayllarini o'chirish"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT pdf_path FROM scans")
    rows = cursor.fetchall()

    deleted_files = 0
    for row in rows:
        if os.path.exists(row["pdf_path"]):
            os.remove(row["pdf_path"])
            deleted_files += 1

    cursor.execute("DELETE FROM scans")
    conn.commit()
    conn.close()

    return {
        "success": True,
        "message": f"Barcha tarix tozalandi. {deleted_files} ta fayl o'chirildi."
    }


@router.get("/stats/summary", summary="Statistika")
def get_stats():
    """Umumiy statistika"""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM scans")
    total_scans = cursor.fetchone()[0]

    cursor.execute("SELECT SUM(page_count) FROM scans")
    total_pages = cursor.fetchone()[0] or 0

    cursor.execute("SELECT SUM(file_size) FROM scans")
    total_size = cursor.fetchone()[0] or 0

    cursor.execute("SELECT created_at FROM scans ORDER BY created_at DESC LIMIT 1")
    last_scan = cursor.fetchone()

    conn.close()

    return {
        "total_scans":    total_scans,
        "total_pages":    total_pages,
        "total_size_mb":  round(total_size / (1024 * 1024), 2),
        "last_scan":      last_scan["created_at"] if last_scan else None,
    }
