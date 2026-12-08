"""One-click demo link signs in only as the fixed demo users of the flagged demo-co tenant."""

from __future__ import annotations

from fastapi.testclient import TestClient
from sqlalchemy import select

from app.db import models as m
from app.db.session import SessionLocal
from app.main import app


def _set_flags(flags: dict | None) -> dict | None:
    db = SessionLocal()
    co = db.scalar(select(m.Company).where(m.Company.slug == "demo-co"))
    old = co.settings
    co.settings = flags
    db.commit()
    db.close()
    return old


def test_demo_link() -> None:
    old = _set_flags({"email_disabled": True})
    try:
        c = TestClient(app, follow_redirects=False)
        r = c.get("/api/v1/auth/demo")
        assert r.status_code == 303 and "wizflow_access_token" in r.cookies
        me = c.get("/api/v1/auth/me", cookies=r.cookies)
        assert me.json()["email"] == "originator@demo.wizflow.biz"
        # Admin needs the demo lock; unknown keys never resolve to a user.
        assert TestClient(app).get("/api/v1/auth/demo?as=admin").status_code == 404
        assert TestClient(app).get("/api/v1/auth/demo?as=approver1@demo.wizflow.biz").status_code == 404
        _set_flags({"email_disabled": True, "demo_locked": True})
        assert TestClient(app, follow_redirects=False).get("/api/v1/auth/demo?as=admin").status_code == 303
        _set_flags({})  # unflagged tenant: link is dead
        assert TestClient(app).get("/api/v1/auth/demo").status_code == 404
    finally:
        _set_flags(old)
