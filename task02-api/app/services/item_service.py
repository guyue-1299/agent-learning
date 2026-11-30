from sqlalchemy.orm import Session
from app.models.item import ItemCreate, ItemUpdate
from app.models.db_models import DBItem

def create_item(db: Session, payload: ItemCreate):
    db_item = DBItem(name=payload.name, price=payload.price)
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    return db_item

def list_items(db: Session):
    return db.query(DBItem).all()

def get_item(db: Session, item_id: int):
    return db.query(DBItem).filter(DBItem.id == item_id).first()

def update_item(db: Session, item_id: int, payload: ItemUpdate):
    db_item = get_item(db, item_id)
    if not db_item:
        return None
    if payload.name is not None:
        db_item.name = payload.name
    if payload.price is not None:
        db_item.price = payload.price
    db.commit()
    db.refresh(db_item)
    return db_item

def delete_item(db: Session, item_id: int):
    db_item = get_item(db, item_id)
    if not db_item:
        return False
    db.delete(db_item)
    db.commit()
    return True