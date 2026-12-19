"""Test chạy trên PostgreSQL thật: TEST_DATABASE_URL, hoặc bản đóng gói pgserver nếu không đặt."""
import os
import tempfile

import pytest

_url = os.environ.get("TEST_DATABASE_URL")
if not _url:
    import pgserver

    _server = pgserver.get_server(tempfile.mkdtemp())
    _url = _server.get_uri().replace("postgresql://", "postgresql+psycopg://")
os.environ["DATABASE_URL"] = _url
os.environ["JWT_SECRET"] = "test-secret-only-for-pytest-0123456789"
os.environ["REDIS_URL"] = ""

from alembic import command  # noqa: E402
from alembic.config import Config  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.core.security import hash_password  # noqa: E402
from app.db.models import Users, UserRoleEnum, UserStatusEnum  # noqa: E402
from app.db.session import SessionLocal  # noqa: E402
from app.main import app  # noqa: E402

PASSWORD = "mat-khau-thu-123"


@pytest.fixture(scope="session", autouse=True)
def schema():
    command.upgrade(Config("alembic.ini"), "head")


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def login(client):
    """login('student') -> (header Authorization, email) của một tài khoản mới."""

    def make(role="student"):
        email = f"{role}-{os.urandom(6).hex()}@example.com"
        with SessionLocal() as db:
            db.add(Users(email=email, full_name="Test", password_hash=hash_password(PASSWORD),
                         role=UserRoleEnum(role), status=UserStatusEnum.ACTIVE))
            db.commit()
        res = client.post("/api/v1/auth/login", json={"email": email, "password": PASSWORD})
        assert res.status_code == 200, res.text
        return {"Authorization": f"Bearer {res.json()['access_token']}"}, email

    return make
