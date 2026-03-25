from pydantic import BaseModel
from typing import List, Optional


class CustomerResponse(BaseModel):
    customer_id: str
    first_name: str
    last_name: str
    email: str
    phone: Optional[str] = None
    address: Optional[str] = None
    date_of_birth: Optional[str] = None
    account_balance: float
    created_at: str

    class Config:
        from_attributes = True


class IngestResponse(BaseModel):
    status: str
    records_processed: int
    message: Optional[str] = None


class PaginatedResponse(BaseModel):
    data: List[CustomerResponse]
    total: int
    page: int
    limit: int
    has_next: bool

    