from fastapi import APIRouter, Depends
from fastapi import APIRouter
from .state import get_guard
from .secure import require_csrf

router = APIRouter()

@router.get("/arm")
def arm_state():
    return {"ok": True, "armed": get_guard().armed}

@router.post("/arm/on")
def arm_on(_: bool = Depends(require_csrf)):
    g = get_guard()
    g.armed = True
    return {"ok": True, "armed": True}

@router.post("/arm/off")
def arm_off(_: bool = Depends(require_csrf)):
    g = get_guard()
    g.armed = False
    return {"ok": True, "armed": False}
