from fastapi import APIRouter

router = APIRouter()

@router.get("/ping")
def ping():
    return {"ok": True, "exchange": "lighter", "note": "stub ping"}
