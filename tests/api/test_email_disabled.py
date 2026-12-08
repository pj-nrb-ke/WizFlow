"""A company with settings.email_disabled sends no email (public demo tenant); others still do."""

from __future__ import annotations

from uuid import uuid4

from app.db import models as m
from app.db.session import SessionLocal
from app.services import notifications


def test_email_disabled_company_sends_nothing(monkeypatch) -> None:
    sent: list[str] = []
    monkeypatch.setattr(notifications, "send_email_notification", lambda to, s, b: sent.append(to))
    db = SessionLocal()
    ids = []
    try:
        for blocked in (True, False):
            suffix = uuid4().hex[:8]
            c = m.Company(name=f"Mail {suffix}", slug=f"mail-{suffix}", settings={"email_disabled": blocked})
            db.add(c)
            db.flush()
            u = m.User(company_id=c.id, email=f"mail-{suffix}@example.com", password_hash="x", full_name="M")
            db.add(u)
            db.flush()
            ids.append(c.id)
            notifications.notify_users(db, company_id=c.id, user_ids=[u.id], title="t", body="b", send_push=False)
        assert sent == [f"mail-{suffix}@example.com"]  # only the non-blocked company's user
    finally:
        db.rollback()
        db.close()
