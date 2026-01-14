import os
import shutil
import uuid
import asyncio
from fastapi import UploadFile
from starlette.concurrency import run_in_threadpool
from .config import config

class StorageService:
    UPLOAD_DIR = "uploads"

    def __init__(self):
        if not os.path.exists(self.UPLOAD_DIR):
            os.makedirs(self.UPLOAD_DIR)

    async def save_file(self, file: UploadFile) -> str:
        file_ext = file.filename.split(".")[-1]
        filename = f"{uuid.uuid4()}.{file_ext}"
        file_path = os.path.join(self.UPLOAD_DIR, filename)

        def _save():
            with open(file_path, "wb") as buffer:
                shutil.copyfileobj(file.file, buffer)

        await run_in_threadpool(_save)
        return file_path

    async def delete_file(self, file_path: str):
        def _delete():
            if os.path.exists(file_path):
                os.remove(file_path)
        await run_in_threadpool(_delete)

class AnalysisService:
    async def analyze(self, file_path: str):
        # Mock OCR and AI analysis
        # In a real scenario, this would call Tesseract or an LLM API
        await asyncio.sleep(0.5) # Simulate processing time
        return {
            "text": "Extracted text from image...",
            "ai_analysis": "This image contains..."
        }

storage_service = StorageService()
analysis_service = AnalysisService()
