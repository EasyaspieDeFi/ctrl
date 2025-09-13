from fastapi import FastAPI
from .state import get_guard
from .routers_hl import router as hl_router
from .routers_lighter import router as lighter_router
from .arm_routes import router as arm_router

app = FastAPI()

@app.get("/status")
def status():
    g = get_guard()
    return {"ok": True, "armed": g.armed, "exchanges": ["HL","LIGHTER"]}

app.include_router(arm_router)
app.include_router(hl_router, prefix="/hl", tags=["hl"])
app.include_router(lighter_router, prefix="/lighter", tags=["lighter"])
