"""A demo_locked company (public demo, shared logins) can read admin pages but not change accounts."""

from __future__ import annotations

from uuid import uuid4

from fastapi.testclient import TestClient

from app.core.security import create_access_token, hash_password
from app.db import models as m
from app.db.session import SessionLocal
from app.main import app

client = TestClient(app)


def test_demo_locked_blocks_account_changes() -> None:
    db = SessionLocal()
    suffix = uuid4().hex[:8]
    company = m.Company(name=f"Locked {suffix}", slug=f"locked-{suffix}", settings={"demo_locked": True})
    db.add(company)
    db.flush()
    role = m.Role(company_id=company.id, slug="company_admin", name="Company Admin")
    user = m.User(company_id=company.id, email=f"locked-{suffix}@example.com",
                  password_hash=hash_password("DemoPass123"), full_name="Demo")
    db.add_all([role, user])
    db.flush()
    db.add(m.UserRole(user_id=user.id, role_id=role.id))
    db.commit()
    h = {"Authorization": "Bearer " + create_access_token(str(user.id), company.id, ["company_admin"])}
    try:
        assert client.get("/api/v1/admin/users", headers=h).status_code == 200
        r = client.post("/api/v1/admin/users", headers=h,
                        json={"email": f"x-{suffix}@example.com", "full_name": "X", "password": "Abcdefgh123", "role_slugs": []})
        assert r.status_code == 403
        r = client.post("/api/v1/auth/change-password", headers=h,
                        json={"current_password": "DemoPass123", "new_password": "NewPass12345"})
        assert r.status_code == 403
        assert client.post("/api/v1/auth/logout-all", headers=h).status_code == 403
    finally:
        db.query(m.UserRole).filter(m.UserRole.user_id == user.id).delete()
        db.query(m.User).filter(m.User.company_id == company.id).delete()
        db.query(m.Role).filter(m.Role.company_id == company.id).delete()
        db.query(m.Company).filter(m.Company.id == company.id).delete()
        db.commit()
        db.close()
