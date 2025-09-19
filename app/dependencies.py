from fastapi import HTTPException, Header, Depends
from typing import Annotated

API_KEY = "test_api_key_12345"

def verify_api_key(api_key: Annotated[str, Header()] = None):
    if api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API key")
    return api_key