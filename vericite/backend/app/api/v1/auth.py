import logging
import re
import secrets
from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.api.stub import stub
from app.core.config import settings
from app.core.deps import current_session
from app.core.security import hash_password, make_access_token, new_refresh_token, now, sha256, verify_password
from app.db.models import EmailTokens, EmailTokenTypeEnum, Users, UserRoleEnum, UserSessions, UserStatusEnum
from app.db.session import get_db

router = APIRouter(prefix="/auth", tags=["auth"])
log = logging.getLogger(__name__)

MAX_FAILED_LOGIN = 5  # QĐ9
LOCK_MINUTES = 15
ACTIVATION_HOURS = 24  # U001 bước 6
MIN_PASSWORD = 8
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
# ponytail: danh sách rút gọn theo NIST SP 800-63B; nối bộ đầy đủ (vd. HaveIBeenPwned) khi triển khai thật
COMMON_PASSWORDS = {
    "12345678", "123456789", "1234567890", "password", "password1", "password123", "qwerty123", "qwertyuiop",
    "11111111", "00000000", "abc12345", "abcd1234", "iloveyou", "matkhau123", "admin123", "welcome1",
    "87654321", "88888888", "12341234", "letmein1", "vericite", "sinhvien",
}
# GĐ-07: cùng một câu cho email mới và email đã có, không để lộ email đã đăng ký
REGISTER_MESSAGE = "Đăng ký thành công. Vui lòng kiểm tra email để kích hoạt tài khoản trong 24 giờ."
RESEND_MESSAGE = "Nếu email này đã đăng ký và chưa kích hoạt, liên kết kích hoạt mới đã được gửi."


class LoginIn(BaseModel):
    email: str
    password: str


class TokenOut(BaseModel):
    access_token: str
    refresh_token: str


class RefreshIn(BaseModel):
    refresh_token: str


class RegisterIn(BaseModel):
    full_name: str = Field(min_length=1, max_length=120)
    email: str = Field(max_length=255)
    password: str = Field(max_length=128)


class TokenIn(BaseModel):
    token: str


class EmailIn(BaseModel):
    email: str


def password_problem(password: str, email: str = "") -> str | None:
    """Lý do mật khẩu không đạt QĐ9, hoặc None nếu đạt."""
    if len(password) < MIN_PASSWORD:
        return f"Mật khẩu phải có ít nhất {MIN_PASSWORD} ký tự"
    lowered = password.lower()
    if lowered in COMMON_PASSWORDS or len(set(password)) == 1 or lowered == email.split("@")[0]:
        return "Mật khẩu này nằm trong danh sách mật khẩu phổ biến hoặc dễ đoán, vui lòng chọn mật khẩu khác"
    return None


def send_activation(db: Session, user: Users) -> None:
    """Vô hiệu liên kết cũ, tạo liên kết mới. Chưa có SMTP nên ghi liên kết ra log (PHAN_CONG)."""
    db.execute(update(EmailTokens).where(
        EmailTokens.user_id == user.id, EmailTokens.token_type == EmailTokenTypeEnum.ACTIVATION,
        EmailTokens.used_at.is_(None)).values(used_at=now()))
    token = secrets.token_urlsafe(32)
    db.add(EmailTokens(user_id=user.id, token_hash=sha256(token), token_type=EmailTokenTypeEnum.ACTIVATION,
                       expires_at=now() + timedelta(hours=ACTIVATION_HOURS)))
    log.warning("Liên kết kích hoạt (thay email): %s/activate?token=%s", settings.app_base_url.rstrip("/"), token)


@router.post("/register", status_code=201)
def register(body: RegisterIn, db: Session = Depends(get_db)):
    email = body.email.strip().lower()
    if not EMAIL_RE.match(email):
        raise HTTPException(422, "Email không hợp lệ")
    if problem := password_problem(body.password, email):
        raise HTTPException(422, problem)
    if not body.full_name.strip():
        raise HTTPException(422, "Vui lòng nhập họ và tên")
    if db.scalar(select(Users.id).where(Users.email == email)) is None:
        user = Users(email=email, full_name=body.full_name.strip(), password_hash=hash_password(body.password),
                     role=UserRoleEnum.STUDENT, status=UserStatusEnum.UNVERIFIED)
        db.add(user)
        db.flush()
        send_activation(db, user)
        db.commit()
    return {"message": REGISTER_MESSAGE}


@router.post("/activate")
def activate(body: TokenIn, db: Session = Depends(get_db)):
    row = db.scalar(select(EmailTokens).where(
        EmailTokens.token_hash == sha256(body.token), EmailTokens.token_type == EmailTokenTypeEnum.ACTIVATION
    ).with_for_update())
    if row is None or row.used_at is not None:
        raise HTTPException(400, "Liên kết kích hoạt không hợp lệ hoặc đã được sử dụng")
    if row.expires_at <= now():
        raise HTTPException(410, "Liên kết kích hoạt đã hết hạn. Vui lòng yêu cầu gửi lại liên kết")
    row.used_at = now()
    user = db.get(Users, row.user_id)
    if user.status == UserStatusEnum.UNVERIFIED:
        user.status, user.activated_at = UserStatusEnum.ACTIVE, now()
    db.commit()
    return {"message": "Kích hoạt tài khoản thành công. Bạn có thể đăng nhập."}


@router.post("/resend-activation")
def resend_activation(body: EmailIn, db: Session = Depends(get_db)):
    user = db.scalar(select(Users).where(Users.email == body.email.strip().lower()))
    if user is not None and user.status == UserStatusEnum.UNVERIFIED:
        send_activation(db, user)
        db.commit()
    return {"message": RESEND_MESSAGE}


@router.post("/login", response_model=TokenOut)
def login(body: LoginIn, request: Request, db: Session = Depends(get_db)):
    user = db.scalar(select(Users).where(Users.email == body.email.strip().lower()).with_for_update())
    wrong = HTTPException(401, "Email hoặc mật khẩu không chính xác")
    if user is None:
        raise wrong
    if user.status == UserStatusEnum.LOCKED_TEMPORARY and user.locked_until and user.locked_until <= now():
        user.status, user.locked_until, user.failed_login_count = UserStatusEnum.ACTIVE, None, 0
    if user.status == UserStatusEnum.LOCKED_TEMPORARY:
        db.commit()
        minutes = max(1, -(-int((user.locked_until - now()).total_seconds()) // 60)) if user.locked_until else LOCK_MINUTES
        raise HTTPException(423, "Tài khoản tạm thời bị khóa đăng nhập trong 15 phút do nhập sai mật khẩu "
                                 f"5 lần liên tiếp. Vui lòng thử lại sau khoảng {minutes} phút")
    if not verify_password(user.password_hash, body.password):
        user.failed_login_count = min(user.failed_login_count + 1, MAX_FAILED_LOGIN)
        if user.failed_login_count >= MAX_FAILED_LOGIN and user.status == UserStatusEnum.ACTIVE:
            user.status = UserStatusEnum.LOCKED_TEMPORARY
            user.locked_until = now() + timedelta(minutes=LOCK_MINUTES)
            db.commit()
            raise HTTPException(423, "Tài khoản tạm thời bị khóa đăng nhập trong 15 phút do nhập sai mật khẩu "
                                     "5 lần liên tiếp. Vui lòng thử lại sau")
        db.commit()
        raise wrong
    if user.status == UserStatusEnum.UNVERIFIED:
        raise HTTPException(403, "Tài khoản chưa kích hoạt. Vui lòng mở liên kết kích hoạt trong email")
    if user.status != UserStatusEnum.ACTIVE:
        raise HTTPException(403, "Tài khoản đã bị khóa. Vui lòng liên hệ quản trị viên")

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


for path in ("/forgot-password", "/reset-password"):
    stub(router, "POST", path, "U017")
