from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict
from .models import ItemType, Category

class ItemCreate(BaseModel):
    title: str = Field(min_length=3, max_length=200)
    description: str = Field(default="", max_length=2000)
    item_type: ItemType
    category: Category
    contact: str = Field(min_length=3, max_length=200)

class ItemUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=3, max_length=200)
    description: Optional[str] = Field(default=None, max_length=2000)
    category: Optional[Category] = None
    contact: Optional[str] = Field(default=None, min_length=3, max_length=200)

class ItemOut(ItemCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    resolved: bool
    created_at: datetime

class Stats(BaseModel):
    total: int
    lost: int
    found: int
    resolved: int