from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import uvicorn
import os

import scan
import history
from database import init_db

app = FastAPI(
    title="ScanPro API",
    description="Document scanning, enhancement and PDF export API",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(scan.router, prefix="/api/scan", tags=["Scan"])
app.include_router(history.router, prefix="/api/history", tags=["History"])

os.makedirs("pdfs", exist_ok=True)
os.makedirs("uploads", exist_ok=True)
app.mount("/pdfs", StaticFiles(directory="pdfs"), name="pdfs")

@app.on_event("startup")
async def startup():
    init_db()

@app.get("/")
def root():
    return {"message": "ScanPro API ishlayapti ✅", "docs": "/docs", "version": "1.0.0"}

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)