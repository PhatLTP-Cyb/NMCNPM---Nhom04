from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.stub import stub
from app.core.deps import current_user
from app.db.models import Users
from app.db.session import get_db
from app.services.quota import get_quota

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me")
def me(user: Users = Depends(current_user), db: Session = Depends(get_db)):
    return {"id": user.id, "email": user.email, "full_name": user.full_name,
            "role": user.role.value, "quota": get_quota(db, user)}


stub(router, "DELETE", "/me", "U018", current_user)
