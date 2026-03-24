# ScanPro — Backend API

FastAPI asosida qurilgan hujjat skanerlash va PDF yaratish backend servisi.

---

## 📁 Loyiha Tuzilmasi

```
scanpro/
├── app/
│   ├── main.py              # FastAPI asosiy fayl
│   ├── database.py          # SQLite ulanish va init
│   ├── routers/
│   │   ├── scan.py          # Rasm yuklash, yaxshilash, PDF eksport
│   │   └── history.py       # PDF tarixi CRUD
│   └── services/
│       ├── enhancer.py      # Rasm yaxshilash (Pillow)
│       └── pdf_service.py   # PDF yaratish
├── pdfs/                    # Yaratilgan PDF fayllar
├── uploads/                 # Vaqtinchalik yuklangan fayllar
├── requirements.txt
└── README.md
```

---

## 🚀 O'rnatish va Ishga Tushirish

### 1. Virtual muhit yaratish
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate
```

### 2. Kutubxonalarni o'rnatish
```bash
pip install -r requirements.txt
```

### 3. Serverni ishga tushirish
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Server manzili: **http://localhost:8000**
API hujjatlar: **http://localhost:8000/docs**

---

## 📡 API Endpointlar

### 🔵 Scan

| Method | URL | Tavsif |
|--------|-----|--------|
| POST | `/api/scan/enhance` | Rasmni yaxshilash |
| POST | `/api/scan/export` | Rasmlarni PDF ga aylantirish |
| GET | `/api/scan/download/{filename}` | PDF yuklab olish |

### 🟢 History

| Method | URL | Tavsif |
|--------|-----|--------|
| GET | `/api/history/` | Barcha tarix (sahifalash + qidirish) |
| GET | `/api/history/{id}` | Bitta skan ma'lumoti |
| DELETE | `/api/history/{id}` | Bitta skanni o'chirish |
| DELETE | `/api/history/` | Barcha tarixni tozalash |
| GET | `/api/history/stats/summary` | Statistika |

---

## 🎛️ Preset Sozlamalar

| Preset | Tavsif |
|--------|--------|
| `auto` | Avtomatik (ko'p hollarda ishlaydi) |
| `document` | Matnli hujjatlar uchun (yuqori kontrast, B&W) |
| `photo` | Fotosuratlar uchun (yumshoq, rangli) |
| `bw` | Qora-oq skan |

---

## 💡 Frontend bilan Ulanish

Frontend (scanpro.html) da API ga ulanish uchun:

```javascript
// Rasm yuklash va PDF yaratish
const formData = new FormData();
formData.append('files', file);
formData.append('preset', 'document');

const response = await fetch('http://localhost:8000/api/scan/export', {
  method: 'POST',
  body: formData
});

const result = await response.json();
console.log(result.pdf_url); // PDF URL
```

---

## 🗄️ Ma'lumotlar Bazasi

SQLite ishlatiladi (`scanpro.db`). Jadval:

```sql
scans (
  id          INTEGER PRIMARY KEY,
  filename    TEXT,       -- PDF fayl nomi
  original    TEXT,       -- Asl rasm nomi
  pdf_path    TEXT,       -- PDF joylashuvi
  page_count  INTEGER,    -- Sahifalar soni
  file_size   INTEGER,    -- Fayl hajmi (bytes)
  settings    TEXT,       -- JSON sozlamalar
  created_at  DATETIME    -- Yaratilgan vaqt
)
```
