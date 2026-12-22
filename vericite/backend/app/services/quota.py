from datetime import datetime
from zoneinfo import ZoneInfo

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.db.models import AuditLogs, Checks, RoleQuotas, UserQuotaOverrides, Users

VN = ZoneInfo("Asia/Ho_Chi_Minh")


def get_quota(db: Session, user: Users) -> dict:
    role = db.get(RoleQuotas, user.role)
    own = db.get(UserQuotaOverrides, user.id)
    start = datetime.now(VN).replace(hour=0, minute=0, second=0, microsecond=0)
    # ponytail: đếm thẳng trong CSDL; chuyển sang khóa Redis user:quota:* của PA03 khi đếm chậm
    used = db.scalar(select(func.count()).select_from(Checks).where(
        Checks.user_id == user.id, Checks.quota_deducted, Checks.created_at >= start))
    # Lượt đã xóa trong ngày vẫn tính (api/v1/history.py ghi DELETE_CHECK kèm quota_day)
    used += db.scalar(select(func.count()).select_from(AuditLogs).where(
        AuditLogs.actor_id == user.id, AuditLogs.action == "DELETE_CHECK",
        AuditLogs.diff_payload["quota_day"].astext == start.date().isoformat()))
    limit = own.daily_check_limit if own else role.daily_check_limit
    return {
        "daily_limit": limit,
        "used_today": used,
        "remaining": max(limit - used, 0),
        "max_citations": own.max_citations_per_check if own else role.max_citations_per_check,
        "max_words": role.max_words_per_check,
    }
