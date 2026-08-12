from typing import List, Optional

from src.main.api.models.base_model  import BaseModel

class Transaction(BaseModel):
    transactionId: int
    type: str
    amount: float
    fromAccountId: Optional[int] = None
    toAccountId: Optional[int] = None
    createdAt: str
    creditId: Optional[int] = None


# {"id":2574,"number":"8737743","balance":1001.5,"transactions":[{"transactionId":2088,"type":"deposit","amount":1001.5,"fromAccountId":null,"toAccountId":2574,"createdAt":"2026-07-10 21:58:35","creditId":null}]}

class TransactionsResponse(BaseModel):
    id: int
    number: str
    balance: float
    transactions: List[Transaction]
