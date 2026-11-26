import os
import pytest
from fastapi.testclient import TestClient

from app.core.database import Base, engine, SessionLocal, get_db
from app.core.init_db import init_db
from app.core.security import create_access_token
from app.models.user import User
from app.main import app

@pytest.fixture(scope="session", autouse=True)
def setup_test_db():
    # Désactiver le rate-limiting pour la suite de tests
    app.state.limiter.enabled = False
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    init_db(db)
    db.close()
    yield
    Base.metadata.drop_all(bind=engine)

@pytest.fixture
def db_session():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@pytest.fixture
def client(db_session):
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    test_client = TestClient(app)
    yield test_client
    app.dependency_overrides.clear()

@pytest.fixture
def auth_headers(db_session):
    user = db_session.query(User).filter(User.username == "admin").first()
    token = create_access_token(subject=user.id)
    return {"Authorization": f"Bearer {token}"}

@pytest.fixture
def auth_cookies(db_session):
    user = db_session.query(User).filter(User.username == "admin").first()
    token = create_access_token(subject=user.id)
    return {"safi_ep_session": token}
