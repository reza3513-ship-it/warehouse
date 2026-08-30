from __future__ import annotations

import jdatetime
from fastapi import Request
from fastapi.templating import Jinja2Templates

from app.config import BASE_DIR
from app.security import verify_password  # noqa: F401  (برای استفاده احتمالی در قالب)

templates = Jinja2Templates(
    directory=str(BASE_DIR / "templates"),
    context_processors=[
        lambda request: {
            "current_user": request.session.get("user"),
            "flashes": request.session.pop("flashes", []),
        }
    ],
)


def _fa_dt(dt) -> str:
    if not dt:
        return "—"
    try:
        fa = jdatetime.datetime.fromgregorian(datetime=dt)
        return fa.strftime("%Y/%m/%d %H:%M")
    except Exception:
        return dt.strftime("%Y-%m-%d %H:%M")


templates.env.filters["fa_dt"] = _fa_dt


def render(request: Request, template_name: str, status_code: int = 200, **context):
    return templates.TemplateResponse(request, template_name, context, status_code=status_code)


def flash(request: Request, message: str, category: str = "info") -> None:
    flashes = request.session.setdefault("flashes", [])
    flashes.append({"message": message, "category": category})
