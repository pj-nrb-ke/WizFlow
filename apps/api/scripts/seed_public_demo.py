"""Provision (or, with DEMO_RESET=1, wipe and re-provision) the PUBLIC demo tenant (slug demo-co).
Touches only demo-co. Nightly on prod via host cron:
  docker exec -w /app -e DEMO_RESET=1 wizflow-api python -m scripts.seed_public_demo
"""
import os
import secrets
import sys

sys.path.insert(0, "/app")
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from sqlalchemy import delete, select

from app.core.security import hash_password
from app.db import models as m
from app.db.session import SessionLocal
from app.services import brevo_mail, notifications

# Belt and braces: no email can leave this process.
brevo_mail._send_via_api = lambda *a, **k: None
brevo_mail._send_via_smtp = lambda *a, **k: None
notifications.send_email_notification = lambda *a, **k: None

import scripts.seed as seed

# Deliberately public: shown on the WIZAG Demo Centre card.
PUBLIC_PW = os.environ.get("DEMO_PW") or "WizFlowDemo#2026"  # empty DEMO_PW (missing file) → default
DEMO_SETTINGS = {"email_disabled": True, "demo_locked": True}
seed.COMPANY_NAME = "Demo Company Ltd"
from sqlalchemy import event


@event.listens_for(m.Company, "init")
def _demo_settings(target, args, kwargs):
    kwargs.setdefault("settings", dict(DEMO_SETTINGS))

db = SessionLocal()
if os.environ.get("DEMO_RESET") == "1":
    old = db.scalar(select(m.Company).where(m.Company.slug == "demo-co"))
    # Only ever wipe the flagged demo tenant; every company FK cascades.
    if old:
        assert (old.settings or {}).get("email_disabled") is True, "demo-co is not flagged as the demo tenant"
        db.execute(delete(m.Company).where(m.Company.id == old.id))
        db.commit()
assert not db.scalar(select(m.User).where(m.User.email.like("%@demo.wizflow.biz"))), "demo users already exist"
assert not db.scalar(select(m.Company).where(m.Company.slug == "demo-co")), "demo-co already exists"
db.close()

seed.seed()

NAMES = {
    "admin@demo.wizflow.biz": "Wanjiku Kamau",
    "originator@demo.wizflow.biz": "Otieno Odhiambo",
    "originator2@demo.wizflow.biz": "Achieng Atieno",
    "approver1@demo.wizflow.biz": "Kiprono Cheruiyot",
    "approver2@demo.wizflow.biz": "Njeri Mwangi",
    "approver3@demo.wizflow.biz": "Mutua Musyoka",
    "approver4@demo.wizflow.biz": "Fatuma Hassan",
    "approver5@demo.wizflow.biz": "Kamau Njoroge",
    "approver6@demo.wizflow.biz": "Wairimu Gitau",
    "approver7@demo.wizflow.biz": "Omondi Ouma",
    "approver8@demo.wizflow.biz": "Chebet Kosgei",
    "ops.user@demo.wizflow.biz": "Juma Bakari",
    "acc1@demo.wizflow.biz": "Akinyi Owino",
    "acc2@demo.wizflow.biz": "Mwende Kilonzo",
}
PUBLIC = ("admin@demo.wizflow.biz", "originator@demo.wizflow.biz")

db = SessionLocal()
co = db.scalar(select(m.Company).where(m.Company.slug == "demo-co"))
co.settings = {**(co.settings or {}), **DEMO_SETTINGS}
gov = db.scalar(select(m.AiGovernance).where(m.AiGovernance.company_id == co.id))
if not gov:
    db.add(m.AiGovernance(company_id=co.id, ai_enabled=False))
else:
    gov.ai_enabled = False
for u in db.scalars(select(m.User).where(m.User.company_id == co.id)):
    u.full_name = NAMES.get(u.email, u.full_name)
    # Only the two public logins are usable; every other demo user gets a random secret.
    u.password_hash = hash_password(PUBLIC_PW if u.email in PUBLIC else secrets.token_urlsafe(24))
db.commit()
for u in db.scalars(select(m.User).where(m.User.company_id == co.id).order_by(m.User.email)):
    print(u.email, "|", u.full_name, "|", [db.get(m.Role, ur.role_id).slug for ur in u.user_roles])
print("company", co.id, co.name, co.settings)
print("instances", db.query(m.WorkflowInstance).filter_by(company_id=co.id).count(),
      "workflows", db.query(m.WorkflowDefinition).filter_by(company_id=co.id).count())
