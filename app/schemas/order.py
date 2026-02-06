from pydantic import BaseModel
from datetime import datetime
from typing import List, Dict, Any
from uuid import UUID
from app.db.models.order import OrderStatus

class OrderItemCreate(BaseModel):
    product_id: int
    name: str
    quantity: int
    price: float

class OrderCreate(BaseModel):
    items: List[Dict[str, Any]]
    total_price: float

class OrderUpdate(BaseModel):
    status: OrderStatus

class OrderResponse(BaseModel):
    id: UUID
    user_id: int
    items: List[Dict[str, Any]]
    total_price: float
    status: OrderStatus
    created_at: datetime
    
    class Config:
        from_attributes = True
