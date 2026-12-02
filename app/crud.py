from sqlalchemy import select, func
from sqlalchemy.orm import Session
from . import models, schemas

def create_item(db: Session, data: schemas.ItemCreate) -> models.Item:
    item = models.Item(**data.model_dump())
    db.add(item); db.commit(); db.refresh(item)
    return item

def list_items(db: Session, item_type=None, category=None, resolved=None, q=None):
    stmt = select(models.Item)
    if item_type: stmt = stmt.where(models.Item.item_type == item_type)
    if category: stmt = stmt.where(models.Item.category == category)
    if resolved is not None: stmt = stmt.where(models.Item.resolved == resolved)
    if q: stmt = stmt.where(models.Item.title.ilike(f"%{q}%"))
    return db.scalars(stmt.order_by(models.Item.created_at.desc())).all()

def get_item(db: Session, item_id: int):
    return db.get(models.Item, item_id)

def update_item(db: Session, item: models.Item, data: schemas.ItemUpdate) -> models.Item:
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(item, k, v)
    db.commit(); db.refresh(item)
    return item

def delete_item(db: Session, item: models.Item) -> None:
    db.delete(item); db.commit()

def resolve_item(db: Session, item: models.Item) -> models.Item:
    item.resolved = True
    db.commit(); db.refresh(item)
    return item

def get_stats(db: Session) -> dict:
    total = db.scalar(select(func.count()).select_from(models.Item)) or 0
    lost = db.scalar(select(func.count()).where(models.Item.item_type == models.ItemType.lost)) or 0
    found = db.scalar(select(func.count()).where(models.Item.item_type == models.ItemType.found)) or 0
    resolved = db.scalar(select(func.count()).where(models.Item.resolved.is_(True))) or 0
    return {"total": total, "lost": lost, "found": found, "resolved": resolved}