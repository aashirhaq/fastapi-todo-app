from sqlalchemy import create_engine, text
from sqlalchemy.pool import StaticPool
from sqlalchemy.orm import sessionmaker
from app.database import Base
from app.main import app
from fastapi.testclient import TestClient
import pytest
from app.models import Todos, Users
from app.routers.users import bcrypt_context
from config.settings import settings

SQLALCHEMY_DATABASE_URL = settings.SQLALCHEMY_TEST_DATABASE_URL

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args = {"check_same_thread": False},
    poolclass = StaticPool
)

TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base.metadata.create_all(bind=engine)

def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        
def override_get_current_user():
    return {'username': 'aashirhaq', 'id': 1, 'user_role': 'admin'}

client = TestClient(app)

@pytest.fixture
def test_todo():
    todo = Todos(
        title = "Learn Code!",
        description = "Need to learn everyday!",
        priority = 5,
        complete = False,
        owner_id = 1
    )
    
    db = TestingSessionLocal()
    db.add(todo)
    db.commit()

    yield todo
    with engine.connect() as connection:
        connection.execute(text("DELETE FROM todos;"))
        connection.commit()
        
@pytest.fixture
def test_user():
    user = Users(
        username = "aashirhaq",
        email = "test@test.com",
        first_name = "Aashir",
        last_name = "Haq",
        password = bcrypt_context.hash("123456"),
        role = "admin",
        phone_number = "+16309452396"
    )
    
    db = TestingSessionLocal()
    db.add(user)
    db.commit()

    yield user
    with engine.connect() as connection:
        connection.execute(text("DELETE FROM users;"))
        connection.commit()        
        
        