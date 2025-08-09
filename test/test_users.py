from .utils import *
from app.routers.users import get_db, get_current_user
from fastapi import status

app.dependency_overrides[get_db] = override_get_db
app.dependency_overrides[get_current_user] = override_get_current_user

def test_return_user(test_user):
    response = client.get("/users")
    assert response.status_code == status.HTTP_200_OK
    assert response.json()['username'] == 'aashirhaq'
    assert response.json()['email'] == 'test@test.com'
    assert response.json()['first_name'] == 'Aashir'
    assert response.json()['last_name'] == 'Haq'
    assert response.json()['role'] == 'admin'
    assert response.json()['phone_number'] == '+16309452396'
    
def test_change_password(test_user):
    # Will match Pydantic todo request named ChangePasswordRequest 
    request_data =\
    {
        'password': "123456",
        'new_password': "654321",
    }
    
    response = client.put("/users/change_password", json=request_data)
    assert response.status_code == status.HTTP_204_NO_CONTENT
    
    db = TestingSessionLocal()
    model = db.query(Users).filter(Users.id == 1).first()
    assert bcrypt_context.verify('654321', model.password) is True
    
def test_change_password_invalid_current_password(test_user):
    request_data =\
    {
        'password': "wrong_password",
        'new_password': "654321",
    }
    
    response = client.put("/users/change_password", json=request_data)
    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert response.json()['detail'] == 'Current password is invalid'    
    
def test_change_phone_number(test_user):
    # Will match Pydantic todo request named ChangePhoneNumberRequest 
    request_data =\
    {
        'phone_number': "1 (630) 945-2396",
    }
    
    response = client.put("/users/change_phone_number", json=request_data)
    assert response.status_code == status.HTTP_204_NO_CONTENT
    
    db = TestingSessionLocal()
    model = db.query(Users).filter(Users.id == 1).first()
    assert model.phone_number == '1 (630) 945-2396'
