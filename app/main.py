from contextlib import asynccontextmanager
from typing import Optional
from fastapi import FastAPI, HTTPException, Depends, Query
from sqlalchemy.orm import Session
from . import crud, schemas, models
from .database import Base, engine, SessionLocal

@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield

tags_metadata = [
    {
        "name": "Объявления",
        "description": "Операции с объявлениями о потерянных и найденных вещах.",
    },
    {
        "name": "Статистика",
        "description": "Получение статистики по объявлениям.",
    },
]


app = FastAPI(
    title="Lost & Found Board",
    version="1.0.0",
    description="API для публикации объявлений о потерянных и найденных вещах. Позволяет создавать, искать и отмечать вещи как возвращенные.",
    contact={
        "name": "Студент",
        "email": "student@example.com",
    },
    openapi_tags=tags_metadata,
    lifespan=lifespan,
    servers=[{"url": "http://localhost:8000", "description": "Local server"}]
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()



@app.post("/items", response_model=schemas.ItemOut, status_code=201, tags=["Объявления"])
def create_item(data: schemas.ItemCreate, db: Session = Depends(get_db)):
    """Создать новое объявление о потерянной или найденной вещи."""
    return crud.create_item(db, data)

@app.get("/items", response_model=list[schemas.ItemOut], tags=["Объявления"])
def list_items(
    item_type: Optional[models.ItemType] = Query(None, description="Тип объявления: lost или found"),
    category: Optional[models.Category] = Query(None, description="Категория вещи"),
    resolved: Optional[bool] = Query(None, description="Возвращена ли вещь владельцу"),
    q: Optional[str] = Query(default=None, min_length=1, description="Поиск по названию"),
    db: Session = Depends(get_db),
):
    """Получить список всех объявлений с возможностью фильтрации и поиска."""
    return crud.list_items(db, item_type, category, resolved, q)

@app.get("/items/{item_id}", response_model=schemas.ItemOut, tags=["Объявления"])
def get_item(item_id: int, db: Session = Depends(get_db)):
    """Получить одно объявление по его ID."""
    item = crud.get_item(db, item_id)
    if not item: raise HTTPException(404, "Item not found")
    return item

@app.patch("/items/{item_id}", response_model=schemas.ItemOut, tags=["Объявления"])
def update_item(item_id: int, data: schemas.ItemUpdate, db: Session = Depends(get_db)):
    """Обновить данные существующего объявления."""
    item = crud.get_item(db, item_id)
    if not item: raise HTTPException(404, "Item not found")
    return crud.update_item(db, item, data)

@app.patch("/items/{item_id}/resolve", response_model=schemas.ItemOut, tags=["Объявления"])
def resolve_item(item_id: int, db: Session = Depends(get_db)):
    """Отметить вещь как возвращенную владельцу."""
    item = crud.get_item(db, item_id)
    if not item: raise HTTPException(404, "Item not found")
    return crud.resolve_item(db, item)

@app.delete("/items/{item_id}", status_code=204, tags=["Объявления"])
def delete_item(item_id: int, db: Session = Depends(get_db)):
    """Удалить объявление из базы данных."""
    item = crud.get_item(db, item_id)
    if not item: raise HTTPException(404, "Item not found")
    crud.delete_item(db, item)

@app.get("/stats", response_model=schemas.Stats, tags=["Статистика"])
def stats(db: Session = Depends(get_db)):
    """Получить общую статистику по всем объявлениям."""
    return crud.get_stats(db)
