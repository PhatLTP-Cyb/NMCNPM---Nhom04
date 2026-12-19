"""Tạo tài khoản đã kích hoạt (dùng khi chưa có đăng ký/email).

    python -m scripts.create_user --email a@example.com --role admin
Mật khẩu lấy từ biến môi trường NEW_USER_PASSWORD, nếu không có thì hỏi.
"""
import argparse
import getpass
import os

from sqlalchemy import select

from app.core.security import hash_password, now
from app.db.models import Users, UserRoleEnum, UserStatusEnum
from app.db.session import SessionLocal

parser = argparse.ArgumentParser()
parser.add_argument("--email", required=True)
parser.add_argument("--role", default="student", choices=[r.value for r in UserRoleEnum])
parser.add_argument("--name", default="Người dùng thử")
args = parser.parse_args()
password = os.environ.get("NEW_USER_PASSWORD") or getpass.getpass("Mật khẩu: ")
if len(password) < 8:
    raise SystemExit("Mật khẩu tối thiểu 8 ký tự (QĐ9)")

with SessionLocal() as db:
    email = args.email.strip().lower()
    if db.scalar(select(Users).where(Users.email == email)):
        raise SystemExit("Email đã tồn tại")
    db.add(Users(email=email, full_name=args.name, password_hash=hash_password(password),
                 role=UserRoleEnum(args.role), status=UserStatusEnum.ACTIVE, activated_at=now()))
    db.commit()
print("Đã tạo", email, args.role)
