from pydantic import BaseModel
from typing import List, Dict

class ProductCreate(BaseModel):
    name: str
    stock: int
    price: float
    tax_percent: float

class BillItem(BaseModel):
    product_id: int
    quantity: int

class BillRequest(BaseModel):
    email: str
    products: List[BillItem]
    paid_amount: float
    denominations: Dict[int, int]