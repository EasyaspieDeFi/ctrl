from typing import Literal, Optional
from pydantic import BaseModel

class ArmRequest(BaseModel):
    armed: bool

class OrderRequest(BaseModel):
    symbol: str
    side: Literal["buy", "sell"]
    qty: float
    price: Optional[float] = None

class PadEvent(BaseModel):
    idx: int
    button: str
    type: Literal["press", "release", "axis"]
    value: Optional[float] = None
