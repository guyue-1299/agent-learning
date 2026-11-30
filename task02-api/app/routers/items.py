from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from app.models.item import ItemCreate, ItemUpdate, ItemOut
from app.services import item_service
from app.core.database import SessionLocal

router = APIRouter(prefix="/items", tags=["items"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("", response_model=ItemOut, status_code=201)
def create(payload: ItemCreate, db: Session = Depends(get_db)):
    return item_service.create_item(db, payload)

@router.get("", response_model=list[ItemOut])
def list_all(db: Session = Depends(get_db)):
    return item_service.list_items(db)

@router.get("/{item_id}", response_model=ItemOut)
def get_one(item_id: int, db: Session = Depends(get_db)):
    item = item_service.get_item(db, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    return item

@router.put("/{item_id}", response_model=ItemOut)
def update(item_id: int, payload: ItemUpdate, db: Session = Depends(get_db)):
    item = item_service.update_item(db, item_id, payload)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    return item

@router.delete("/{item_id}", status_code=204)
def remove(item_id: int, db: Session = Depends(get_db)):
    success = item_service.delete_item(db, item_id)
    if not success:
        raise HTTPException(status_code=404, detail="Item not found")
    return None