# Public demo tenant: runbook

**Company:** "Demo Company Ltd" (slug `demo-co`) on prod, https://app.wizflow.biz.
**Public logins:** `admin@demo.wizflow.biz` (company admin + manager) and `originator@demo.wizflow.biz` (requester). They share one password, which is shown on the WIZAG Demo Centre card.
**Safety flags** (in `companies.settings`):
- `email_disabled`: no email leaves the tenant.
- `demo_locked`: no password, 2FA, user, role, invite, settings or integration changes, and no per-account login lockout.

AI is also off for the tenant (`ai_governance.ai_enabled=false`).
The other 12 demo users get random passwords on every run.

## How it works

`apps/api/scripts/seed_public_demo.py` (re)builds the tenant. With `DEMO_RESET=1` it first deletes `demo-co`; every company foreign key cascades. It refuses to delete a `demo-co` that isn't flagged `email_disabled`. It never touches other companies.

The password comes from env `DEMO_PW`, and falls back to the default in the script. On the VPS, the password lives in **`/opt/wizflow/.demo_pw`** (root-only, outside git).

Nightly reset: root crontab on the VPS, 00:00 UTC = 03:00 Nairobi:

```
0 0 * * * docker exec -w /app -e DEMO_RESET=1 -e DEMO_PW="$(cat /opt/wizflow/.demo_pw 2>/dev/null)" wizflow-api python -m scripts.seed_public_demo >> /var/log/wizflow-demo-reset.log 2>&1
```

## Rotate the public password

Run this on the VPS (`ssh contabo-wizcrm`) as root. The folder doesn't matter.

1. Save the new password as the baseline. The nightly reset reads this file, so the new password survives resets:
   ```
   printf '%s' 'NEW-PASSWORD' > /opt/wizflow/.demo_pw && chmod 600 /opt/wizflow/.demo_pw
   ```
2. Apply it now. This also wipes visitor changes:
   ```
   docker exec -w /app -e DEMO_RESET=1 -e DEMO_PW="$(cat /opt/wizflow/.demo_pw)" wizflow-api python -m scripts.seed_public_demo
   ```
3. Update the Demo Centre card with the new password.

**Sessions:** step 2 deletes and recreates the demo users, so every existing session and token stops working on the next request ("User not found"). Visitors must log in again.

**Nightly reset:** it re-applies whatever is in `/opt/wizflow/.demo_pw`. If that file is missing or empty, it falls back to the default password in the script. Change that default only if you want it in git; the password is public anyway.

## Verify

From any machine:

```
curl -s -o /dev/null -w "%{http_code}\n" -H "Content-Type: application/json" \
  -d '{"email":"admin@demo.wizflow.biz","password":"NEW-PASSWORD"}' https://api.wizflow.biz/api/v1/auth/login
```

- The new password should return `200` and the old one `401`.
- Do the same for `originator@demo.wizflow.biz`.
- Optional: check the reset log in `/var/log/wizflow-demo-reset.log` (the last lines print the company id and `instances 189 workflows 16`).
