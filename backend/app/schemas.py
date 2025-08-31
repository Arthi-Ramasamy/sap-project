from pydantic import BaseModel, Field
from typing import List, Optional

class ParsedRequest(BaseModel):
    item: str = Field(..., description="Main product requested")
    quantity: int = 1
    max_price: Optional[float] = None
    currency: Optional[str] = None
    vendor_preference: List[str] = []
    delivery_deadline_days: Optional[int] = None
    must_be_preferred_vendor: bool = False
    additional_notes: Optional[str] = None
    clarification_needed: bool = False
    clarification_question: Optional[str] = None


class ParseInput(BaseModel):
    text: str
