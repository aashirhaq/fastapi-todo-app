from typing import Annotated
from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, HTTPException, status, Path
from ..database import SessionLocal
from ..models import Todos
from pydantic import BaseModel, Field
from .auth import get_current_user

router = APIRouter(
    prefix='/todos',
    tags=['todos']
)

def get_db():
    db = SessionLocal()
    try:    
        yield db
    finally:
        db.close()
        
db_dependency = Annotated[Session, Depends(get_db)]
user_dependency = Annotated[dict, Depends(get_current_user)]

class TodoRequest(BaseModel):
    title: str = Field(min_length=3)
    description: str = Field(min_length=5, max_length=100)
    priority: int = Field(gt=0, lt=6)
    complete: bool



@router.get("/", status_code=status.HTTP_200_OK)
def read_all_todos(user: user_dependency, db: db_dependency):    
    return db.query(Todos).filter(Todos.owner_id == user.get('id')).all()

@router.get("/todo/{todo_id}", status_code=status.HTTP_200_OK)
def read_todo(
        user: user_dependency,
        db: db_dependency, 
        todo_id: int = Path(gt=0)
    ):
    record = db.query(Todos).filter(Todos.id == todo_id)\
        .filter(Todos.owner_id == user.get('id')).first()
    
    if record is None:
        raise HTTPException(status_code=404, detail='Todo not found.')
    else:
        return record

@router.post("/todo", status_code=status.HTTP_201_CREATED)
def create_todo(
        user: user_dependency,
        db: db_dependency, 
        todo_request: TodoRequest
    ):
        
    record = Todos(**todo_request.model_dump(), owner_id=user.get('id'))
    
    db.add(record)
    db.commit()
    
    
@router.put("/todo/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
def update_todo(
        user: user_dependency,
        db: db_dependency, 
        todo_request: TodoRequest, 
        todo_id: int = Path(gt=0)
    ):
    record = db.query(Todos).filter(Todos.id == todo_id)\
        .filter(Todos.owner_id == user.get('id')).first()
    
    if record is None:
        raise HTTPException(status_code=404, detail='Todo not found.')
        
    record.title = todo_request.title
    record.description = todo_request.description
    record.priority = todo_request.priority
    record.complete = todo_request.complete
    
    db.add(record)
    db.commit()
    
@router.delete("/todo/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_todo(
        user: user_dependency,
        db: db_dependency,
        todo_id: int = Path(gt=0)
    ):
    record = db.query(Todos).filter(Todos.id == todo_id)\
        .filter(Todos.owner_id == user.get('id')).first()
    
    if record is None:
        raise HTTPException(status_code=404, detail='Todo not found.')
    
    db.delete(record)
    db.commit()