from  pydantic import BaseModel, Field

class ItemCreate(BaseModel):
  
  name: str = Field(..., min_length=1, max_length=100)
  
  price: float = Field(..., ge=0)

  
class ItemUpdate(BaseModel):
   
  name: str | None = Field(None, min_length=1, max_length=100)

  price: float | None = Field(None, ge=0)

class ItemOut(BaseModel):
 
  id: int
 
  name: str

  price: float