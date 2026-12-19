from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.stub import stub
from app.core.config import settings
from app.core.deps import current_session
from app.core.security import make_access_token, new_refresh_token, now, sha256, verify_password
from app.db.models import Users, UserSessions, UserStatusEnum
from app.db.session import get_db

router = APIRouter(prefix="/auth", tags=["auth"])

MAX_FAILED_LOGIN = 5  # QĐ9
LOCK_MINUTES = 15


class LoginIn(BaseModel):
    email: str
    password: str


class TokenOut(BaseModel):
    access_token: str
    refresh_token: str


class RefreshIn(BaseModel):
    refresh_token: str


@router.post("/login", response_model=TokenOut)
def login(body: LoginIn, request: Request, db: Session = Depends(get_db)):
    user = db.scalar(select(Users).where(Users.email == body.email.strip().lower()).with_for_update())
    wrong = HTTPException(401, "Email hoặc mật khẩu không đúng")
    if user is None:
        raise wrong
    if user.status == UserStatusEnum.LOCKED_TEMPORARY and user.locked_until and user.locked_until <= now():
        user.status, user.locked_until, user.failed_login_count = UserStatusEnum.ACTIVE, None, 0
    if user.status == UserStatusEnum.LOCKED_TEMPORARY:
        raise HTTPException(423, "Tài khoản bị khóa tạm 15 phút do nhập sai nhiều lần")
    if not verify_password(user.password_hash, body.password):
        user.failed_login_count = min(user.failed_login_count + 1, MAX_FAILED_LOGIN)
        if user.failed_login_count >= MAX_FAILED_LOGIN and user.status == UserStatusEnum.ACTIVE:
            user.status = UserStatusEnum.LOCKED_TEMPORARY
            user.locked_until = now() + timedelta(minutes=LOCK_MINUTES)
        db.commit()
        raise wrong
    if user.status != UserStatusEnum.ACTIVE:
        raise HTTPException(403, "Tài khoản chưa kích hoạt hoặc đã bị khóa")

    user.failed_login_count, user.last_login_at = 0, now()
    refresh = new_refresh_token()
    session = UserSessions(
        user_id=user.id, refresh_token_hash=sha256(refresh),
        user_agent=(request.headers.get("user-agent") or "")[:300],
        expires_at=now() + timedelta(days=settings.refresh_token_days),
    )
    db.add(session)
    db.commit()
    return TokenOut(access_token=make_access_token(user.id, session.id), refresh_token=refresh)


@router.post("/refresh", response_model=TokenOut)
def refresh(body: RefreshIn, db: Session = Depends(get_db)):
    session = db.scalar(select(UserSessions).where(UserSessions.refresh_token_hash == sha256(body.refresh_token)))
    if session is None or session.revoked_at or session.expires_at <= now():
        raise HTTPException(401, "Phiên đã hết hạn")
    user = db.get(Users, session.user_id)
    if user.status != UserStatusEnum.ACTIVE:
        raise HTTPException(401, "Tài khoản không hoạt động")
    return TokenOut(access_token=make_access_token(user.id, session.id), refresh_token=body.refresh_token)


@router.post("/logout", status_code=204)
def logout(session: UserSessions = Depends(current_session), db: Session = Depends(get_db)):
    session.revoked_at = now()
    db.commit()


for path, use_case in [("/register", "U001"), ("/activate", "U016"), ("/resend-activation", "U016"),
                       ("/forgot-password", "U017"), ("/reset-password", "U017")]:
    stub(router, "POST", path, use_case)
