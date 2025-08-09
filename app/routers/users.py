from typing import Annotated
from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, status, HTTPException
from ..database import SessionLocal
from ..models import Users
from pydantic import BaseModel, Field, field_validator
from .auth import get_current_user
from passlib.context import CryptContext
import phonenumbers

router = APIRouter(
    prefix='/users',
    tags=['users']
)

def get_db():
    db = SessionLocal()
    try:    
        yield db
    finally:
        db.close()
        
db_dependency = Annotated[Session, Depends(get_db)]
user_dependency = Annotated[dict, Depends(get_current_user)]
bcrypt_context = CryptContext(schemes=['bcrypt'], deprecated='auto')

class ChangePasswordRequest(BaseModel):
    password: str
    new_password: str = Field(min_length=6)
    
class ChangePhoneNumberRequest(BaseModel):
    phone_number: str
    
    @field_validator('phone_number')
    def validate_phone(cls, v):
        try:
            parsed = phonenumbers.parse(v, "US")
            if not phonenumbers.is_valid_number(parsed):
                raise ValueError('Invalid phone number')
        except:
            raise ValueError('Invalid phone number format')
        return v
    
    

@router.get("/", status_code=status.HTTP_200_OK)
def get_user(
        user: user_dependency,
        db: db_dependency
    ):
    
    return db.query(Users).filter(Users.id == user.get('id')).first()

@router.put("/change_password", status_code=status.HTTP_204_NO_CONTENT)
def change_password(
        user: user_dependency,
        db: db_dependency,
        form_data: ChangePasswordRequest
    ):
    
    record = db.query(Users).filter(Users.id == user.get('id')).first()
    
    if not bcrypt_context.verify(form_data.password, record.password):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='Current password is invalid')
    
    record.password = bcrypt_context.hash(form_data.new_password)
    
    db.add(record)
    db.commit()

@router.put("/change_phone_number", status_code=status.HTTP_204_NO_CONTENT)
def change_phone_number(
        user: user_dependency,
        db: db_dependency,
        form_data: ChangePhoneNumberRequest
    ):
    
    record = db.query(Users).filter(Users.id == user.get('id')).first()
    
    record.phone_number = form_data.phone_number
    db.add(record)
    db.commit()
    