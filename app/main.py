import asyncio
from fastapi import FastAPI, UploadFile, File, Depends, HTTPException, Request, BackgroundTasks, Header
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from .config import config
from .dependencies import limiter, auth_guard, get_user_id
from .services import storage_service, analysis_service
import hmac
import hashlib

app = FastAPI()

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

async def verify_webhook_signature(request: Request, x_signature: str = Header(None)):
    if not x_signature:
        raise HTTPException(status_code=400, detail="Missing signature")

    body = await request.body()
    # verify signature
    expected_signature = hmac.new(
        config.WEBHOOK_SECRET.encode(),
        body,
        hashlib.sha256
    ).hexdigest()

    if not hmac.compare_digest(expected_signature, x_signature):
        raise HTTPException(status_code=401, detail="Invalid signature")

@app.post("/analyze")
@limiter.limit(config.RATE_LIMIT_PER_IP)
@limiter.limit(config.RATE_LIMIT_PER_USER, key_func=get_user_id)
async def analyze_screenshot(
    request: Request,
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    user_id: str = Depends(auth_guard)
):
    # 1. Validate File Limits
    if file.content_type not in config.ALLOWED_CONTENT_TYPES:
        raise HTTPException(status_code=400, detail="Invalid file type")

    # Check size (approximate using seek end or content-length if trusted)
    # Ideally, read in chunks and count. For simplicity, checking file.size after spool or seek.
    file.file.seek(0, 2)
    size = file.file.tell()
    file.file.seek(0)

    if size > config.MAX_UPLOAD_SIZE:
        raise HTTPException(status_code=413, detail="File too large")

    # 2. Save File
    try:
        file_path = await storage_service.save_file(file)
    except Exception as e:
        raise HTTPException(status_code=500, detail="Failed to save file")

    # 3. Analyze
    try:
        result = await analysis_service.analyze(file_path)
    except Exception as e:
        # If analysis fails, we still might want to delete if retention says so
        if not config.STORE_RAW_IMAGES:
             await storage_service.delete_file(file_path)
        raise HTTPException(status_code=500, detail="Analysis failed")

    # 4. Data Retention / Cleanup
    if not config.STORE_RAW_IMAGES:
        background_tasks.add_task(storage_service.delete_file, file_path)

    # Store Extracted Text (Mocked)
    if config.STORE_EXTRACTED_TEXT:
        # In real app: save result['text'] to DB
        pass

    return result

@app.post("/webhook")
async def webhook(request: Request, signature_verified: None = Depends(verify_webhook_signature)):
    return {"status": "received"}
