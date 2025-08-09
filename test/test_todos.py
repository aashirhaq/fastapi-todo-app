
from .utils import *
from app.routers.todos import get_db, get_current_user
from fastapi import status
    
app.dependency_overrides[get_db] = override_get_db
app.dependency_overrides[get_current_user] = override_get_current_user

def test_read_all_authenticated(test_todo):
    response = client.get("/todos")
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == [
        {
            'id': 1,
            'title': "Learn Code!",
            'description': "Need to learn everyday!",
            'priority': 5,
            'complete': False,
            'owner_id': 1
        }
    ]
    
def test_read_one_authenticated(test_todo):
    response = client.get("/todos/todo/1")
    assert response.status_code == status.HTTP_200_OK
    assert response.json() ==\
        {
            'id': 1,
            'title': "Learn Code!",
            'description': "Need to learn everyday!",
            'priority': 5,
            'complete': False,
            'owner_id': 1
        }
        
def test_read_one_authenticated_not_found():
    response = client.get("/todos/todo/99")
    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json() ==\
        {
            'detail': 'Todo not found.',
        }    
        
def test_create_todo(): # No need for fixure here because we are creating new todo
    # Will match Pydantic todo request named TodoRequest 
    request_data =\
    {
        'title': "New Todo!",
        'description': "New todo description!",
        'priority': 5,
        'complete': False
    }
    
    response = client.post("/todos/todo", json=request_data)
    assert response.status_code == status.HTTP_201_CREATED
    
    db = TestingSessionLocal()
    model = db.query(Todos).filter(Todos.id == 1).first()
    assert model.title == request_data.get('title')
    assert model.description == request_data.get('description')
    assert model.priority == request_data.get('priority')
    assert model.complete == request_data.get('complete')
    
def test_updated_todo(test_todo):
    # Will match Pydantic todo request named TodoRequest 
    request_data =\
    {
        'title': "Change the title of todo already saved",
        'description': "Need to learn everyday!",
        'priority': 5,
        'complete': False
    }
    
    response = client.put("/todos/todo/1", json=request_data)
    assert response.status_code == status.HTTP_204_NO_CONTENT
    
    db = TestingSessionLocal()
    model = db.query(Todos).filter(Todos.id == 1).first()
    assert model.title == "Change the title of todo already saved"

def test_updated_todo_not_found():
    # Will match Pydantic todo request named TodoRequest 
    request_data =\
    {
        'title': "Change the title of todo already saved",
        'description': "Need to learn everyday!",
        'priority': 5,
        'complete': False
    }
    
    response = client.put("/todos/todo/99", json=request_data)
    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json() ==\
        {
            'detail': 'Todo not found.',
        }

def test_delete_todo(test_todo):
    response = client.delete("/todos/todo/1")
    assert response.status_code == status.HTTP_204_NO_CONTENT
    
    db = TestingSessionLocal()
    model = db.query(Todos).filter(Todos.id == 1).first()
    assert model is None

def test_delete_todo_not_found():
    response = client.delete("/todos/todo/99")
    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json() ==\
    {
        'detail': 'Todo not found.',
    }
