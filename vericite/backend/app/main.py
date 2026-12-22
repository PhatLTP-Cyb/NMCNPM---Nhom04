from fastapi import Depends, FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.api.v1 import auth, checks, guest, history, others, users
from app.db.session import get_db

app = FastAPI(title="VeriCite API", docs_url="/api/v1/docs", openapi_url="/api/v1/openapi.json")

for module in (auth, users, checks, history, guest, others):
    app.include_router(module.router, prefix="/api/v1")

FIELD_NAMES = {"title": "Tiêu đề", "text": "Văn bản", "source_text": "Tài liệu nguồn", "email": "Email",
               "password": "Mật khẩu", "full_name": "Họ và tên", "token": "Liên kết", "risk_mode": "Chế độ rủi ro"}


@app.exception_handler(RequestValidationError)
def validation_error(_: Request, exc: RequestValidationError):
    """Câu báo lỗi trả cho người dùng viết tiếng Việt (PLAN mục 5); giữ danh sách gốc trong 'errors'."""
    first = exc.errors()[0] if exc.errors() else {}
    field = FIELD_NAMES.get(str(first.get("loc", ["", ""])[-1]), "Dữ liệu")
    kind, ctx = first.get("type", ""), first.get("ctx") or {}
    if kind == "missing":
        message = f"{field}: chưa nhập"
    elif kind == "string_too_long":
        message = f"{field}: vượt quá {ctx.get('max_length')} ký tự"
    elif kind == "string_too_short":
        message = f"{field}: chưa nhập"
    else:
        message = f"{field}: không hợp lệ"
    return JSONResponse(status_code=422, content={"detail": message, "errors": jsonable(exc.errors())})


def jsonable(errors: list) -> list:
    return [{k: v for k, v in e.items() if k in ("type", "loc", "msg")} for e in errors]


@app.get("/api/v1/health")
def health(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    return {"status": "ok"}
