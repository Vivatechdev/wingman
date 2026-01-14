from pydantic import BaseModel
from typing import Optional
from datetime import date
from .models import Plan

class UserBase(BaseModel):
    email: str

class UserCreate(UserBase):
    pass

class User(UserBase):
    id: int
    stripe_customer_id: Optional[str] = None
    plan: Plan

    class Config:
        from_attributes = True

class DailyUsage(BaseModel):
    date: date
    count: int

    class Config:
        from_attributes = True
