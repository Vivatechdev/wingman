import os

class Config:
    MAX_UPLOAD_SIZE = int(os.getenv("MAX_UPLOAD_SIZE", 5 * 1024 * 1024))  # 5MB
    ALLOWED_CONTENT_TYPES = os.getenv("ALLOWED_CONTENT_TYPES", "image/jpeg,image/png,image/webp").split(",")

    # Rate Limiting
    RATE_LIMIT_PER_IP = os.getenv("RATE_LIMIT_PER_IP", "10/minute")
    RATE_LIMIT_PER_USER = os.getenv("RATE_LIMIT_PER_USER", "5/minute")

    # Data Retention
    STORE_EXTRACTED_TEXT = os.getenv("STORE_EXTRACTED_TEXT", "True").lower() == "true"
    STORE_RAW_IMAGES = os.getenv("STORE_RAW_IMAGES", "False").lower() == "true"

    # Webhook
    WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET", "supersecret")

config = Config()
