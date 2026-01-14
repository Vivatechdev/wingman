from fastapi import FastAPI, Depends, HTTPException, UploadFile, File, Header, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List
import shutil
import uuid
import os
import datetime
import time

from . import models, schemas, database

# Create tables
models.Base.metadata.create_all(bind=database.engine)

app = FastAPI()

# Dependency
def get_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()

def check_quota(user_id: int, db: Session):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        # Auto-register user for simplicity
        user = models.User(id=user_id, plan_type="Free")
        db.add(user)
        db.commit()
        db.refresh(user)

    if user.plan_type == "Free":
        # Count analyses in last 24 hours
        one_day_ago = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=1)
        count = db.query(models.Analysis).filter(
            models.Analysis.user_id == user_id,
            models.Analysis.created_at >= one_day_ago
        ).count()
        if count >= 3:
            raise HTTPException(status_code=429, detail="Free plan quota exceeded (3/day)")

def process_analysis_task(analysis_id: str):
    db = database.SessionLocal()
    try:
        # Simulate processing time
        time.sleep(5)

        analysis = db.query(models.Analysis).filter(models.Analysis.id == analysis_id).first()
        if not analysis:
            return

        # Simulate OCR result (Mock)
        extracted_chat = [
            {"sender": "Alice", "message": "Hello!"},
            {"sender": "Bob", "message": "Hi there, how are you?"},
            {"sender": "Alice", "message": "I am good, thanks!"}
        ]

        # Simulate AI output (Mock)
        ai_output = {
            "summary": "A friendly conversation between Alice and Bob.",
            "sentiment": "Positive",
            "intent": "Greeting",
            "participants": ["Alice", "Bob"]
        }

        analysis.extracted_chat_json = extracted_chat
        analysis.ai_output_json = ai_output
        analysis.status = "completed"
        db.commit()
    finally:
        db.close()

@app.post("/v1/analysis", response_model=schemas.AnalysisResponse)
async def create_analysis(
    files: List[UploadFile] = File(...),
    x_user_id: int = Header(..., alias="X-User-ID"),
    db: Session = Depends(get_db),
    background_tasks: BackgroundTasks = BackgroundTasks()
):
    # Validate file count
    if len(files) < 1 or len(files) > 5:
        raise HTTPException(status_code=400, detail="Must upload between 1 and 5 images")

    # Check quota
    check_quota(x_user_id, db)

    # Save files
    saved_paths = []
    # Ensure uploads directory exists
    os.makedirs("uploads", exist_ok=True)

    for file in files:
        # Generate unique filename
        # Sanitize filename
        safe_filename = os.path.basename(file.filename)
        filename = f"{uuid.uuid4()}_{safe_filename}"
        file_path = os.path.join("uploads", filename)

        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        saved_paths.append(file_path)

    # Create DB record
    db_analysis = models.Analysis(
        user_id=x_user_id,
        image_paths=saved_paths,
        status="processing"
    )
    db.add(db_analysis)
    db.commit()
    db.refresh(db_analysis)

    # Trigger background task
    background_tasks.add_task(process_analysis_task, db_analysis.id)

    return db_analysis

@app.get("/v1/analysis/{analysis_id}", response_model=schemas.AnalysisDetailResponse)
def get_analysis(
    analysis_id: str,
    db: Session = Depends(get_db)
):
    analysis = db.query(models.Analysis).filter(models.Analysis.id == analysis_id).first()
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")
    return analysis
