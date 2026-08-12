from src.main.api.models.base_model import BaseModel
from typing import  Optional

class CreditRepayRequest(BaseModel):
    creditId: Optional[int] = None
    accountId: int
    amount: float

