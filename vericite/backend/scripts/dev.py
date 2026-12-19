"""Chạy API không cần Docker (Windows): python -m scripts.dev

PostgreSQL đóng gói sẵn (pgserver), dữ liệu ở ~/.vericite-pgdata. Không có Redis nên task chạy ngay trong API.
Tạo sẵn 4 tài khoản demo nếu đặt biến DEMO_PASSWORD.
"""
import os
from pathlib import Path

import pgserver

server = pgserver.get_server(Path.home() / ".vericite-pgdata")
os.environ["DATABASE_URL"] = server.get_uri().replace("postgresql://", "postgresql+psycopg://")
os.environ.setdefault("JWT_SECRET", "chi-dung-khi-chay-dev-tren-may-ca-nhan")
os.environ["REDIS_URL"] = ""

import uvicorn  # noqa: E402
from alembic import command  # noqa: E402
from alembic.config import Config  # noqa: E402
from sqlalchemy import select  # noqa: E402

command.upgrade(Config("alembic.ini"), "head")

from app.core.security import hash_password, now  # noqa: E402
from app.db.models import Users, UserRoleEnum, UserStatusEnum  # noqa: E402
from app.db.session import SessionLocal  # noqa: E402

if password := os.environ.get("DEMO_PASSWORD"):
    with SessionLocal() as db:
        for role in UserRoleEnum:
            email = f"{role.value}@example.com"
            if not db.scalar(select(Users).where(Users.email == email)):
                db.add(Users(email=email, full_name=f"Demo {role.value}", role=role, status=UserStatusEnum.ACTIVE,
                             password_hash=hash_password(password), activated_at=now()))
        db.commit()

uvicorn.run("app.main:app", host="127.0.0.1", port=8000)
