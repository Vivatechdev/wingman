from fastapi import Header, HTTPException, Request, Depends
from slowapi import Limiter
from slowapi.util import get_remote_address
from .config import config

# Mock database of valid API keys
VALID_API_KEYS = {
    "user1_key": "user1",
    "user2_key": "user2"
}

async def auth_guard(x_api_key: str = Header(...)):
    if x_api_key not in VALID_API_KEYS:
        raise HTTPException(status_code=401, detail="Invalid API Key")
    return VALID_API_KEYS[x_api_key]

# Rate Limiter setup
limiter = Limiter(key_func=get_remote_address)

def get_user_id(request: Request):
    # This assumes auth_guard has run or we extract it manually
    # However, for rate limiting dependency, we might need to extract it directly
    api_key = request.headers.get("x-api-key")
    if api_key and api_key in VALID_API_KEYS:
        return VALID_API_KEYS[api_key]
    return "anonymous"
