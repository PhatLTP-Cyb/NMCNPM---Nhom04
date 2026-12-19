from fastapi import Depends, FastAPI
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.api.v1 import auth, checks, others, users
from app.db.session import get_db

app = FastAPI(title="VeriCite API", docs_url="/api/v1/docs", openapi_url="/api/v1/openapi.json")

for module in (auth, users, checks, others):
    app.include_router(module.router, prefix="/api/v1")


@app.get("/api/v1/health")
def health(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    return {"status": "ok"}
