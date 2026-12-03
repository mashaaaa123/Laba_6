from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict
from .models import ItemType, Category

class ItemCreate(BaseModel):
    title: str = Field(..., description="Название вещи (например, 'Черный зонт')", min_length=3, max_length=200)
    description: str = Field(default="", description="Подробное описание (где и когда потеряли/нашли)", max_length=2000)
    item_type: ItemType = Field(..., description="Тип объявления: 'lost' (потеряно) или 'found' (найдено)")
    category: Category = Field(..., description="Категория вещи (phone, wallet, documents, keys, other)")
    contact: str = Field(..., description="Как с вами связаться (телефон, телеграм, почта)", min_length=3, max_length=200)

class ItemUpdate(BaseModel):
    title: Optional[str] = Field(default=None, description="Новое название вещи", min_length=3, max_length=200)
    description: Optional[str] = Field(default=None, description="Новое описание", max_length=2000)
    category: Optional[Category] = Field(default=None, description="Новая категория")
    contact: Optional[str] = Field(default=None, description="Новый контакт для связи", min_length=3, max_length=200)

class ItemOut(ItemCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int = Field(..., description="Уникальный ID объявления")
    resolved: bool = Field(..., description="Статус: возвращена ли вещь владельцу")
    created_at: datetime = Field(..., description="Дата и время создания объявления")

class Stats(BaseModel):
    total: int = Field(..., description="Общее количество объявлений")
    lost: int = Field(..., description="Количество потерянных вещей")
    found: int = Field(..., description="Количество найденных вещей")
    resolved: int = Field(..., description="Количество возвращенных вещей")
