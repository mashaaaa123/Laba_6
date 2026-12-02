from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Depends, Query
from sqlalchemy.orm import Session
from . import crud, schemas, models
from .database import Base, engine, SessionLocal
from typing import Optional

@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield

app = FastAPI(title="Lost & Found Board", version="1.0.0", lifespan=lifespan)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.post("/items", response_model=schemas.ItemOut, status_code=201)
def create_item(data: schemas.ItemCreate, db: Session = Depends(get_db)):
    return crud.create_item(db, data)

@app.get("/items", response_model=list[schemas.ItemOut])
def list_items(
    item_type: Optional[models.ItemType] = None,
    category: Optional[models.Category] = None,
    resolved: Optional[bool] = None,
    q: Optional[str] = Query(default=None, min_length=1),
    db: Session = Depends(get_db),
):
    return crud.list_items(db, item_type, category, resolved, q)

@app.get("/items/{item_id}", response_model=schemas.ItemOut)
def get_item(item_id: int, db: Session = Depends(get_db)):
    item = crud.get_item(db, item_id)
    if not item: raise HTTPException(404, "Item not found")
    return item

@app.patch("/items/{item_id}", response_model=schemas.ItemOut)
def update_item(item_id: int, data: schemas.ItemUpdate, db: Session = Depends(get_db)):
    item = crud.get_item(db, item_id)
    if not item: raise HTTPException(404, "Item not found")
    return crud.update_item(db, item, data)

@app.patch("/items/{item_id}/resolve", response_model=schemas.ItemOut)
def resolve_item(item_id: int, db: Session = Depends(get_db)):
    item = crud.get_item(db, item_id)
    if not item: raise HTTPException(404, "Item not found")
    return crud.resolve_item(db, item)

@app.delete("/items/{item_id}", status_code=204)
def delete_item(item_id: int, db: Session = Depends(get_db)):
    item = crud.get_item(db, item_id)
    if not item: raise HTTPException(404, "Item not found")
    crud.delete_item(db, item)

@app.get("/stats", response_model=schemas.Stats)
def stats(db: Session = Depends(get_db)):
    return crud.get_stats(db)