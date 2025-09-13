from pydantic import BaseModel, Field
from typing import Optional, Literal

Side = Literal["buy","sell"]

class PaperOrder(BaseModel):
    symbol: str = Field(..., examples=["BTC-PERP"])
    side: Side
    qty: float = Field(..., gt=0)
    price: Optional[float] = None  # None => market
