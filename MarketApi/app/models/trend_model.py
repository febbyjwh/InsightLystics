from pydantic import BaseModel
from typing import Optional

class TrendResponse(BaseModel):
    year: int
    Olahraga: Optional[int] = 0
    Pertukangan: Optional[int] = 0
    MakananMinuman: Optional[int] = 0
    Elektronik: Optional[int] = 0
    HandphoneTablet: Optional[int] = 0
    Kesehatan: Optional[int] = 0