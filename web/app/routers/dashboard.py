from __future__ import annotations

from fastapi import APIRouter, Depends, Request

from app.database import get_db
from app.deps import get_current_user
from app.models import User
from app.services import dashboard_stats
from app.templating import render
from sqlalchemy.orm import Session

router = APIRouter(tags=["dashboard"])


@router.get("/")
def index(
    request: Request,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    stats = dashboard_stats(db)
    return render(request, "dashboard.html", stats=stats)
