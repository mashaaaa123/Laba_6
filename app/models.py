from datetime import datetime, timezone
from sqlalchemy import String, Boolean, DateTime, Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column
from enum import Enum
from .database import Base

class ItemType(str, Enum):
    lost = "lost"
    found = "found"

class Category(str, Enum):
    phone = "phone"
    wallet = "wallet"
    documents = "documents"
    keys = "keys"
    other = "other"

class Item(Base):
    __tablename__ = "items"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(200))
    description: Mapped[str] = mapped_column(String(2000), default="")
    item_type: Mapped[ItemType] = mapped_column(SAEnum(ItemType))
    category: Mapped[Category] = mapped_column(SAEnum(Category))
    contact: Mapped[str] = mapped_column(String(200))
    resolved: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )