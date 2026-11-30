from fastapi import FastAPI
from app.routers import items, stream  # 加上 stream
from app.core.database import engine, Base
from app.models import db_models

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Task02 API")
app.include_router(items.router)
app.include_router(stream.router) # 加上这一行

@app.get("/health")
def health():
    return {"status": "ok"}