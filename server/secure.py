import os
from fastapi import Header, HTTPException

CSRF_ENV_KEY = "CTRL_CSRF_KEY"
_secret = os.getenv(CSRF_ENV_KEY, "")

async def require_csrf(x_ctrl_csrf: str = Header(None)):
    if not _secret:
        # If unset, allow but warn in logs
        return True
    if not x_ctrl_csrf or x_ctrl_csrf != _secret:
        raise HTTPException(status_code=403, detail="forbidden")
    return True
