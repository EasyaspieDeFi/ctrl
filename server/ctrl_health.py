from fastapi import APIRouter
import os
from eth_account import Account

router = APIRouter(prefix="/_ctrl")

@router.get("/health", include_in_schema=True)
def ctrl_health():
    pk = os.environ.get("HL_PRIVATE_KEY")
    acct = Account.from_key(pk) if pk else None
    return {"ok": True, "address": getattr(acct, "address", None), "env_address": os.getenv("HL_ADDRESS")}
