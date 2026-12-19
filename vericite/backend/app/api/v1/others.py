"""Các nhóm API chưa làm. Ai nhận nhóm nào thì tách ra tệp riêng (vd. moderation.py)."""
from fastapi import APIRouter

from app.api.stub import stub
from app.core.deps import current_user, require_role

router = APIRouter()
lecturer = require_role("lecturer")
moderator = require_role("moderator")
admin = require_role("admin")

ROUTES = [
    ("GET", "/guest/quota", "U003", None),
    ("POST", "/guest/checks", "U003", None),
    ("POST", "/batches", "U009", lecturer),
    ("GET", "/batches", "U009", lecturer),
    ("GET", "/batches/{batch_id}", "U009", lecturer),
    ("GET", "/feedbacks/mine", "U010", current_user),
    ("GET", "/moderation/feedbacks", "U011", moderator),
    ("POST", "/moderation/feedbacks/{feedback_id}/claim", "U011", moderator),
    ("POST", "/moderation/feedbacks/{feedback_id}/release", "U011", moderator),
    ("POST", "/moderation/feedbacks/{feedback_id}/decide", "U011", moderator),
    ("GET", "/moderation/citations", "U012", moderator),
    ("POST", "/moderation/citations", "U012", moderator),
    ("PATCH", "/moderation/citations/{citation_id}", "U012", moderator),
    ("DELETE", "/moderation/citations/{citation_id}", "U012", moderator),
    ("GET", "/moderation/audit-logs", "U012", require_role("moderator", "admin")),
    ("GET", "/admin/users", "U013", admin),
    ("PATCH", "/admin/users/{user_id}", "U013", admin),
    ("DELETE", "/admin/users/{user_id}", "U013", admin),
    ("GET", "/admin/quotas/roles", "U014", admin),
    ("PUT", "/admin/quotas/roles", "U014", admin),
    ("GET", "/admin/quotas/users/{user_id}", "U014", admin),
    ("PUT", "/admin/quotas/users/{user_id}", "U014", admin),
    ("DELETE", "/admin/quotas/users/{user_id}", "U014", admin),
    ("GET", "/admin/stats", "U015", admin),
    ("GET", "/notifications", "U010", current_user),
    ("PATCH", "/notifications/{notification_id}", "U010", current_user),
]

for method, path, use_case, guard in ROUTES:
    stub(router, method, path, use_case, guard)
