import uuid

import jwt
from fastapi import Depends, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.security import now, read_access_token
from app.db.models import Checks, SecurityAccessLogs, Users, UserSessions, UserStatusEnum
from app.db.session import get_db

bearer = HTTPBearer(auto_error=False)


def current_session(
    creds: HTTPAuthorizationCredentials | None = Depends(bearer), db: Session = Depends(get_db)
) -> UserSessions:
    if creds is None:
        raise HTTPException(401, "Chưa đăng nhập")
    try:
        sid = uuid.UUID(read_access_token(creds.credentials)["sid"])
    except (jwt.PyJWTError, ValueError):
        raise HTTPException(401, "Phiên không hợp lệ hoặc đã hết hạn")
    session = db.get(UserSessions, sid)
    # Tra phiên trong CSDL để khóa tài khoản / đăng xuất có hiệu lực ngay (U013)
    if session is None or session.revoked_at or session.expires_at <= now():
        raise HTTPException(401, "Phiên không hợp lệ hoặc đã hết hạn")
    return session


def current_user(session: UserSessions = Depends(current_session), db: Session = Depends(get_db)) -> Users:
    user = db.get(Users, session.user_id)
    if user is None or user.status != UserStatusEnum.ACTIVE:
        raise HTTPException(401, "Tài khoản không hoạt động")
    return user


def forbid(db: Session, request: Request, user: Users, event: str):
    db.add(SecurityAccessLogs(
        user_id=user.id, event_type=event, http_method=request.method,
        request_path=request.url.path[:300], http_status=403,
    ))
    db.commit()
    raise HTTPException(403, "Bạn không có quyền truy cập")


def require_role(*roles: str):
    def check(request: Request, user: Users = Depends(current_user), db: Session = Depends(get_db)) -> Users:
        if user.role.value not in roles:
            forbid(db, request, user, "UNAUTHORIZED_ACCESS")
        return user

    return check


def owned_check(
    check_id: uuid.UUID, request: Request, user: Users = Depends(current_user), db: Session = Depends(get_db)
) -> Checks:
    check = db.get(Checks, check_id)
    if check is None:
        raise HTTPException(404, "Không tìm thấy lượt kiểm tra")
    if check.user_id != user.id:
        forbid(db, request, user, "FORBIDDEN_RESOURCE")
    return check
