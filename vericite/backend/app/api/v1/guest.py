"""U003: dùng thử cho khách vãng lai (S01). Chỉ Lớp 1, không lưu lượt hay văn bản (QĐ1)."""
import threading
from collections import Counter
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.adapters.academic import get_academic
from app.adapters.llm import LLMError, get_llm
from app.core.config import settings
from app.db.models import ReasonCodes, VerificationLabelEnum
from app.db.session import get_db
from app.pipeline import layer1
from app.pipeline.count import count_citations
from app.services.quota import VN

router = APIRouter(prefix="/guest", tags=["guest"])

DAILY_LIMIT = 3  # QĐ1
MAX_CITATIONS = 5
DAY_SECONDS = 86_400

_memory: dict[str, int] = {}
_lock = threading.Lock()


class GuestIn(BaseModel):
    text: str = Field(min_length=1, max_length=5_000)


def _client_ip(request: Request) -> str:
    # Nginx đặt X-Real-IP; chạy dev không qua Nginx thì lấy địa chỉ kết nối
    return request.headers.get("x-real-ip") or (request.client.host if request.client else "unknown")


def _key(request: Request) -> str:
    return f"guest:quota:{_client_ip(request)}:{datetime.now(VN).date().isoformat()}"


def _redis():
    if not settings.redis_url:
        return None
    import redis  # có sẵn qua celery[redis]

    return redis.Redis.from_url(settings.redis_url)


def _used(key: str) -> int:
    if r := _redis():
        return int(r.get(key) or 0)
    return _memory.get(key, 0)


def _take(key: str) -> int:
    """Tăng bộ đếm và trả số lượt đã dùng sau khi tăng."""
    if r := _redis():
        used = r.incr(key)
        r.expire(key, DAY_SECONDS)
        return used
    # ponytail: không có Redis (dev, test) thì đếm trong bộ nhớ tiến trình, khởi động lại là mất
    with _lock:
        _memory[key] = _memory.get(key, 0) + 1
        return _memory[key]


def _give_back(key: str) -> None:
    if r := _redis():
        r.decr(key)
    else:
        with _lock:
            _memory[key] = max(0, _memory.get(key, 0) - 1)


@router.get("/quota")
def guest_quota(request: Request):
    used = _used(_key(request))
    return {"daily_limit": DAILY_LIMIT, "remaining": max(DAILY_LIMIT - used, 0), "max_citations": MAX_CITATIONS}


@router.post("/checks")
def guest_check(body: GuestIn, request: Request, db: Session = Depends(get_db)):
    # Đếm tất định trước: quá 5 trích dẫn thì từ chối ngay, không gọi LLM, không trừ lượt (TC09)
    count = count_citations(body.text)
    if count > MAX_CITATIONS:
        raise HTTPException(422, f"Phát hiện {count} trích dẫn, dùng thử chỉ cho phép tối đa {MAX_CITATIONS} trích dẫn mỗi lượt")
    key = _key(request)
    used = _take(key)
    if used > DAILY_LIMIT:
        _give_back(key)
        raise HTTPException(429, "Bạn đã dùng hết 3 lượt dùng thử hôm nay. Đăng ký tài khoản miễn phí để tiếp tục kiểm tra")

    try:
        citations = get_llm().extract(body.text)
    except LLMError:
        _give_back(key)  # lỗi hệ thống không tính lượt (NFR-08)
        raise HTTPException(503, "Dịch vụ bóc tách đang gián đoạn. Lượt này không bị tính, vui lòng thử lại sau")

    # Bám văn bản như luồng chính (pipeline/run.py): bỏ mục không có nguyên văn trong đầu vào
    grounded, cursor = [], 0
    for c in citations:
        start = body.text.find(c.raw_text, cursor)
        if start >= 0:
            cursor = start + len(c.raw_text)
            grounded.append(c)
    grounded = grounded[:MAX_CITATIONS]

    academic = get_academic()
    titles = dict(db.execute(select(ReasonCodes.code, ReasonCodes.title_vi)).all())
    labels = Counter()
    items = []
    for order, c in enumerate(grounded, 1):
        v = layer1.verify(db, academic, c)
        labels[v.label.value] += 1
        items.append({"order": order, "raw_text": c.raw_text, "label": v.label.value, "reason_code": v.reason_code,
                      "reason_title": titles.get(v.reason_code), "reason_text": v.reason_text,
                      "source_url": v.source_url})
    return {
        "remaining": max(DAILY_LIMIT - used, 0),
        "summary": {"total": len(items), **{lb.value: labels[lb.value] for lb in VerificationLabelEnum}},
        "items": items,
    }
