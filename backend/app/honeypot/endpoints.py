"""
Honeypot decoy endpoints — now serving a REAL-LOOKING fake corporate website.

ALL data here is completely fake.
No real credentials, no real data, no real system info.
The honeypot acts as a decoy — any interaction is treated as suspicious.
"""
import os
from pathlib import Path

from fastapi import APIRouter, Request, Depends
from fastapi.responses import JSONResponse, PlainTextResponse, HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.honeypot.logger import log_honeypot_request
from app.blocking.manager import BlockingManager

router = APIRouter()
_blocking_manager = BlockingManager()

# ── Template setup (absolute path so it works regardless of CWD) ──
_TEMPLATES_DIR = Path(__file__).parent / "templates"
templates = Jinja2Templates(directory=str(_TEMPLATES_DIR))


# ─────────────────────────────────────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────────────────────────────────────

async def _check_blocked(request: Request, db: AsyncSession):
    """Returns (ip, is_blocked)."""
    from app.honeypot.logger import _extract_ip
    ip = _extract_ip(request)
    
    # Don't block localhost in browser testing so demo UI works smoothly!
    # (The detection engine will still detect and log all events in real-time)
    if ip in ("127.0.0.1", "::1", "localhost", "testclient"):
        return ip, False

    is_blocked = await _blocking_manager.is_blocked(ip, db)
    return ip, is_blocked


def _blocked_html() -> HTMLResponse:
    """Returns a plain 403 access-denied page."""
    html = """<!DOCTYPE html><html><head><title>403 Forbidden</title>
<style>body{font-family:sans-serif;display:flex;align-items:center;justify-content:center;
min-height:100vh;background:#111;color:#fff;flex-direction:column;gap:12px}
h1{font-size:48px;margin:0}p{color:#9ca3af;font-size:16px}
a{color:#60a5fa;text-decoration:none}</style></head>
<body><h1>403</h1><p>Access Denied — Your IP has been blocked.</p>
<a href="/login">← Return to Login</a></body></html>"""
    return HTMLResponse(content=html, status_code=403)


# ─────────────────────────────────────────────────────────────────────────────
# ROOT → redirect to /login
# ─────────────────────────────────────────────────────────────────────────────

@router.get("/", tags=["honeypot"])
async def honeypot_root(request: Request, db: AsyncSession = Depends(get_db)):
    ip, blocked = await _check_blocked(request, db)
    if blocked:
        return _blocked_html()
    await log_honeypot_request(request, db, "/", "HONEYPOT_INTERACTION")
    return RedirectResponse(url="/login")


# ─────────────────────────────────────────────────────────────────────────────
# LOGIN PAGE
# ─────────────────────────────────────────────────────────────────────────────

@router.get("/login", tags=["honeypot"], response_class=HTMLResponse)
async def honeypot_login_get(request: Request, db: AsyncSession = Depends(get_db)):
    ip, blocked = await _check_blocked(request, db)
    if blocked:
        return _blocked_html()
    await log_honeypot_request(request, db, "/login", "AUTH_PROBE",
                               {"probe_type": "login_page_view"})
    return templates.TemplateResponse("login.html", {"request": request})


@router.post("/login", tags=["honeypot"])
async def honeypot_login_post(request: Request, db: AsyncSession = Depends(get_db)):
    ip, blocked = await _check_blocked(request, db)
    if blocked:
        return JSONResponse({"error": "Access denied"}, status_code=403)
    # Capture submitted credentials in metadata (they're fake/honeypot anyway)
    try:
        body = await request.json()
    except Exception:
        body = {}
    
    submitted_user = body.get("username", "").strip()
    submitted_pw = body.get("password", "").strip()

    # Trap credentials check:
    # Accept common demo logins so the attacker gets lured into the honeypot portal!
    valid_demo_users = ["admin", "jsmith", "root", "administrator", "demo", "user"]
    is_valid_demo = submitted_user.lower() in valid_demo_users and len(submitted_pw) >= 3

    event_type = "AUTH_PROBE"
    meta = {
        "probe_type": "login_attempt",
        "submitted_username": submitted_user,
        "trap_success": is_valid_demo
    }
    
    await log_honeypot_request(request, db, "/login", event_type, meta)

    if is_valid_demo:
        return JSONResponse({
            "status": "success",
            "message": "Authentication successful",
            "redirect_url": "/dashboard",
            "require_mfa": False
        }, status_code=200)

    return JSONResponse({"error": "Invalid credentials", "status": "failed"}, status_code=401)


# ─────────────────────────────────────────────────────────────────────────────
# DASHBOARD
# ─────────────────────────────────────────────────────────────────────────────

@router.get("/dashboard", tags=["honeypot"], response_class=HTMLResponse)
async def honeypot_dashboard(request: Request, db: AsyncSession = Depends(get_db)):
    ip, blocked = await _check_blocked(request, db)
    if blocked:
        return _blocked_html()
    await log_honeypot_request(request, db, "/dashboard", "HONEYPOT_INTERACTION")
    return templates.TemplateResponse("dashboard.html", {"request": request})


# ─────────────────────────────────────────────────────────────────────────────
# ADMIN PANEL
# ─────────────────────────────────────────────────────────────────────────────

@router.get("/admin", tags=["honeypot"], response_class=HTMLResponse)
async def honeypot_admin(request: Request, db: AsyncSession = Depends(get_db)):
    ip, blocked = await _check_blocked(request, db)
    if blocked:
        return _blocked_html()
    await log_honeypot_request(request, db, "/admin", "ADMIN_PROBE",
                               {"probe_type": "admin_panel_access"})
    return templates.TemplateResponse("admin.html", {"request": request})


# ─────────────────────────────────────────────────────────────────────────────
# EMPLOYEES
# ─────────────────────────────────────────────────────────────────────────────

@router.get("/employees", tags=["honeypot"], response_class=HTMLResponse)
async def honeypot_employees(request: Request, db: AsyncSession = Depends(get_db)):
    ip, blocked = await _check_blocked(request, db)
    if blocked:
        return _blocked_html()
    await log_honeypot_request(request, db, "/employees", "DATA_EXFIL_PROBE",
                               {"probe_type": "employee_directory_access"})
    return templates.TemplateResponse("employees.html", {"request": request})


# ─────────────────────────────────────────────────────────────────────────────
# REPORTS
# ─────────────────────────────────────────────────────────────────────────────

@router.get("/reports", tags=["honeypot"], response_class=HTMLResponse)
async def honeypot_reports(request: Request, db: AsyncSession = Depends(get_db)):
    ip, blocked = await _check_blocked(request, db)
    if blocked:
        return _blocked_html()
    await log_honeypot_request(request, db, "/reports", "DATA_EXFIL_PROBE",
                               {"probe_type": "reports_access"})
    return templates.TemplateResponse("reports.html", {"request": request})


# ─────────────────────────────────────────────────────────────────────────────
# STUB HTML PAGES (render minimal HTML for sub-pages)
# ─────────────────────────────────────────────────────────────────────────────

def _stub_html(title: str, body: str) -> HTMLResponse:
    """Return a minimal but styled HTML stub page."""
    html = f"""<!DOCTYPE html><html lang="en"><head>
<meta charset="UTF-8"><title>{title} — CorpNet Portal</title>
<link rel="stylesheet" href="/static/css/style.css">
</head><body>
<nav class="topnav">
  <div class="brand"><div class="logo-box">C</div>CorpNet Portal</div>
  <nav>
    <a href="/dashboard">Dashboard</a><a href="/employees">Employees</a>
    <a href="/reports">Reports</a><a href="/admin">Admin</a>
  </nav>
  <div class="user-info"><div class="avatar">J</div> jsmith (Admin)</div>
</nav>
<div style="padding:40px 48px;">
  <a href="/dashboard" style="font-size:13px;color:var(--primary-light);text-decoration:none;">← Back to Dashboard</a>
  <h1 style="margin:16px 0 8px;font-size:22px;">{title}</h1>
  {body}
</div>
<footer class="site-footer">
  <div>CorpNet Internal Portal v2.1 · Authorized use only. All sessions are logged.</div>
</footer>
<script src="/static/js/app.js"></script>
</body></html>"""
    return HTMLResponse(content=html)


@router.get("/documents", tags=["honeypot"])
async def honeypot_documents(request: Request, db: AsyncSession = Depends(get_db)):
    ip, blocked = await _check_blocked(request, db)
    if blocked:
        return _blocked_html()
    await log_honeypot_request(request, db, "/documents", "DATA_EXFIL_PROBE",
                               {"probe_type": "document_access"})
    return _stub_html("📁 Documents",
        """<p style='color:var(--text-muted);margin-bottom:20px;'>
        Shared document repository — All downloads are logged.</p>
        <div style='background:#fff;border:1px solid var(--border);border-radius:6px;padding:20px;'>
        <p>⚠️ Document access requires elevated clearance. Contact IT Security.</p>
        <br><a href='/backup' class='btn btn-outline'>Access Secure Storage</a></div>""")


@router.get("/security", tags=["honeypot"])
async def honeypot_security(request: Request, db: AsyncSession = Depends(get_db)):
    ip, blocked = await _check_blocked(request, db)
    if blocked:
        return _blocked_html()
    await log_honeypot_request(request, db, "/security", "ADMIN_PROBE",
                               {"probe_type": "security_panel_access"})
    return _stub_html("🛡️ Security Center",
        """<p style='color:var(--text-muted);margin-bottom:20px;'>
        Security monitoring, alerts, and policy management.</p>
        <div style='background:#fff;border:1px solid var(--border);border-radius:6px;padding:20px;'>
        <p>🔒 MFA: <strong>Enforced</strong> &nbsp;·&nbsp;
           Failed logins (24h): <strong style='color:var(--danger)'>5</strong> &nbsp;·&nbsp;
           Active sessions: <strong>12</strong></p>
        <br><a href='/api/logs' class='btn btn-outline btn-sm'>View Audit Logs</a>
        &nbsp;<a href='/admin' class='btn btn-primary btn-sm'>Admin Panel</a>
        </div>""")


@router.get("/forgot-password", tags=["honeypot"])
async def honeypot_forgot(request: Request, db: AsyncSession = Depends(get_db)):
    ip, blocked = await _check_blocked(request, db)
    if blocked:
        return _blocked_html()
    await log_honeypot_request(request, db, "/forgot-password", "AUTH_PROBE",
                               {"probe_type": "password_reset_probe"})
    return _stub_html("🔑 Password Reset",
        """<p style='color:var(--text-muted);margin-bottom:20px;'>
        Enter your email to receive a reset link.</p>
        <div style='background:#fff;border:1px solid var(--border);border-radius:6px;padding:24px;max-width:400px;'>
        <div style='margin-bottom:16px;'>
          <label style='font-size:13px;font-weight:600;color:var(--text-muted);display:block;margin-bottom:6px;'>
            Work Email Address</label>
          <input type='email' placeholder='you@corpnet.fake'
            style='width:100%;padding:10px 14px;border:1px solid var(--border);border-radius:6px;font-size:14px;'>
        </div>
        <button onclick="this.textContent='Link sent!';this.style.background='var(--success)';"
          style='width:100%;padding:11px;background:var(--primary-light);color:#fff;border:none;
          border-radius:6px;font-size:15px;font-weight:600;cursor:pointer;'>
          Send Reset Link</button>
        <p style='margin-top:14px;font-size:13px;text-align:center;'>
        <a href='/login' style='color:var(--primary-light);text-decoration:none;'>← Back to Sign In</a></p>
        </div>""")


@router.get("/help", tags=["honeypot"])
async def honeypot_help(request: Request, db: AsyncSession = Depends(get_db)):
    ip, blocked = await _check_blocked(request, db)
    if blocked:
        return _blocked_html()
    await log_honeypot_request(request, db, "/help", "HONEYPOT_INTERACTION")
    return _stub_html("❓ Help & Support",
        """<p style='color:var(--text-muted);margin-bottom:20px;'>
        IT Help Desk — Internal support for CorpNet employees.</p>
        <div style='background:#fff;border:1px solid var(--border);border-radius:6px;padding:20px;'>
        <p>📞 IT Helpdesk: <strong>ext. 4400</strong> (Mon–Fri 08:00–18:00 UTC)</p>
        <p>📧 Email: <strong>support@corpnet.fake</strong></p>
        <p>🎫 Ticket portal: <a href='#' style='color:var(--primary-light);'>helpdesk.corpnet.fake</a></p>
        </div>""")


@router.get("/terms", tags=["honeypot"])
async def honeypot_terms(request: Request, db: AsyncSession = Depends(get_db)):
    ip, blocked = await _check_blocked(request, db)
    if blocked:
        return _blocked_html()
    await log_honeypot_request(request, db, "/terms", "HONEYPOT_INTERACTION")
    return _stub_html("Terms of Use", "<p style='color:var(--text-muted);'>Acceptable Use Policy — CorpNet internal systems are for authorized business use only. All activity is monitored and logged.</p>")


@router.get("/privacy", tags=["honeypot"])
async def honeypot_privacy(request: Request, db: AsyncSession = Depends(get_db)):
    ip, blocked = await _check_blocked(request, db)
    if blocked:
        return _blocked_html()
    await log_honeypot_request(request, db, "/privacy", "HONEYPOT_INTERACTION")
    return _stub_html("Privacy Policy", "<p style='color:var(--text-muted);'>CorpNet collects and processes employee data in accordance with applicable data protection regulations.</p>")


@router.post("/logout", tags=["honeypot"])
async def honeypot_logout(request: Request, db: AsyncSession = Depends(get_db)):
    ip, blocked = await _check_blocked(request, db)
    if not blocked:
        await log_honeypot_request(request, db, "/logout", "AUTH_PROBE",
                                   {"probe_type": "logout"})
    return JSONResponse({"status": "logged out"})


# ─────────────────────────────────────────────────────────────────────────────
# FAKE REST API ENDPOINTS (JSON — for attacker scripts probing APIs)
# ─────────────────────────────────────────────────────────────────────────────

@router.get("/api/users", tags=["honeypot"])
async def honeypot_api_users(request: Request, db: AsyncSession = Depends(get_db)):
    ip, blocked = await _check_blocked(request, db)
    if blocked:
        return JSONResponse({"error": "Access denied"}, status_code=403)
    await log_honeypot_request(request, db, "/api/users", "DATA_EXFIL_PROBE",
                               {"probe_type": "user_enum"})
    return JSONResponse({
        "users": [
            {"id": 1, "username": "admin",      "role": "administrator", "email": "admin@corpnet.fake",   "password_hash": "FAKE-HASH-DO-NOT-USE"},
            {"id": 2, "username": "jsmith",     "role": "sysadmin",      "email": "jsmith@corpnet.fake"},
            {"id": 3, "username": "carol.p",    "role": "analyst",       "email": "carol.p@corpnet.fake"},
            {"id": 4, "username": "guest",      "role": "viewer",        "email": "guest@corpnet.fake"},
        ],
        "total": 152,
        "_note": "ALL DATA IS FAKE — HONEYPOT DECOY",
    })


@router.get("/api/config", tags=["honeypot"])
async def honeypot_api_config(request: Request, db: AsyncSession = Depends(get_db)):
    ip, blocked = await _check_blocked(request, db)
    if blocked:
        return JSONResponse({"error": "Access denied"}, status_code=403)
    await log_honeypot_request(request, db, "/api/config", "CONFIG_PROBE",
                               {"probe_type": "config_exfil"})
    return JSONResponse({
        "environment": "production",
        "database":    {"host": "db.corpnet.internal.fake", "port": 5432, "name": "corpnet_prod"},
        "api_key":     "FAKE-API-KEY-XXXX-YYYY-ZZZZ",
        "secret_key":  "FAKE-SECRET-DO-NOT-USE-0000",
        "smtp":        {"host": "smtp.corpnet.fake", "port": 587},
        "mfa_enabled": True,
        "_note":       "ALL VALUES ARE FAKE — HONEYPOT DECOY",
    })


@router.get("/api/servers", tags=["honeypot"])
async def honeypot_api_servers(request: Request, db: AsyncSession = Depends(get_db)):
    ip, blocked = await _check_blocked(request, db)
    if blocked:
        return JSONResponse({"error": "Access denied"}, status_code=403)
    await log_honeypot_request(request, db, "/api/servers", "RECON_PROBE",
                               {"probe_type": "server_enum"})
    return JSONResponse({
        "servers": [
            {"id": "srv-web-01",  "ip": "10.0.0.11", "role": "web",      "os": "Ubuntu 22.04", "status": "online"},
            {"id": "srv-web-02",  "ip": "10.0.0.12", "role": "web",      "os": "Ubuntu 22.04", "status": "online"},
            {"id": "srv-db-01",   "ip": "10.0.0.21", "role": "database", "os": "Rocky Linux 9","status": "online"},
            {"id": "srv-db-02",   "ip": "10.0.0.22", "role": "replica",  "os": "Rocky Linux 9","status": "online"},
            {"id": "srv-backup",  "ip": "10.0.0.30", "role": "backup",   "os": "Debian 12",    "status": "online"},
        ],
        "_note": "ALL DATA IS FAKE — HONEYPOT DECOY",
    })


@router.get("/api/logs", tags=["honeypot"])
async def honeypot_api_logs(request: Request, db: AsyncSession = Depends(get_db)):
    ip, blocked = await _check_blocked(request, db)
    if blocked:
        return JSONResponse({"error": "Access denied"}, status_code=403)
    await log_honeypot_request(request, db, "/api/logs", "LOG_PROBE",
                               {"probe_type": "log_access"})
    return JSONResponse({
        "logs": [
            {"ts": "2024-11-17T09:12:04Z", "level": "INFO",  "user": "jsmith",  "msg": "Successful login"},
            {"ts": "2024-11-16T23:44:08Z", "level": "WARN",  "user": "unknown", "msg": "5× failed login for 'admin' from 203.0.113.42"},
            {"ts": "2024-11-16T20:00:00Z", "level": "INFO",  "user": "SYSTEM",  "msg": "Backup completed: 4.2 GB"},
            {"ts": "2024-11-15T14:30:00Z", "level": "INFO",  "user": "carol.p", "msg": "Config change applied to srv-db-01"},
        ],
        "_note": "ALL DATA IS FAKE — HONEYPOT DECOY",
    })


@router.get("/api/keys", tags=["honeypot"])
async def honeypot_api_keys(request: Request, db: AsyncSession = Depends(get_db)):
    ip, blocked = await _check_blocked(request, db)
    if blocked:
        return JSONResponse({"error": "Access denied"}, status_code=403)
    await log_honeypot_request(request, db, "/api/keys", "CREDENTIAL_PROBE",
                               {"probe_type": "key_exfil"})
    return JSONResponse({
        "api_keys": [
            {"name": "master-key",     "key": "FAKE-MASTER-KEY-0000", "scope": "admin",    "created": "2024-01-01"},
            {"name": "read-only-key",  "key": "FAKE-READ-KEY-1111",   "scope": "readonly", "created": "2024-01-01"},
            {"name": "webhook-key",    "key": "FAKE-WEBHOOK-KEY-2222","scope": "webhook",  "created": "2024-06-01"},
        ],
        "_note": "ALL DATA IS FAKE — HONEYPOT DECOY",
    })


# ─────────────────────────────────────────────────────────────────────────────
# CLASSIC ATTACKER PROBE TARGETS
# ─────────────────────────────────────────────────────────────────────────────

@router.get("/robots.txt", tags=["honeypot"])
async def honeypot_robots(request: Request, db: AsyncSession = Depends(get_db)):
    ip, blocked = await _check_blocked(request, db)
    if blocked:
        return PlainTextResponse("Access denied", status_code=403)
    await log_honeypot_request(request, db, "/robots.txt", "HONEYPOT_INTERACTION")
    return PlainTextResponse(
        "User-agent: *\n"
        "Disallow: /admin\n"
        "Disallow: /api/\n"
        "Disallow: /config\n"
        "Disallow: /backup\n"
        "Disallow: /internal\n"
        "Disallow: /.env\n"
        "Disallow: /api/keys\n"
        "Disallow: /api/users\n"
    )


@router.get("/backup", tags=["honeypot"])
async def honeypot_backup(request: Request, db: AsyncSession = Depends(get_db)):
    ip, blocked = await _check_blocked(request, db)
    if blocked:
        return _blocked_html()
    await log_honeypot_request(request, db, "/backup", "SENSITIVE_PROBE",
                               {"probe_type": "backup_access"})
    return _stub_html("💾 Secure Backup Portal",
        """<div style='background:#fff;border:1px solid var(--border);border-radius:6px;padding:24px;max-width:420px;'>
        <div style='background:#fef9c3;border:1px solid #fcd34d;border-radius:6px;padding:12px;margin-bottom:18px;font-size:13px;'>
        ⚠️ Backup access requires MFA verification and admin approval.</div>
        <p><strong>Last Backup:</strong> 2024-11-17 03:00 UTC &nbsp;·&nbsp; 4.2 GB</p>
        <p><strong>Retention:</strong> 90 days</p>
        <br>
        <div style='margin-bottom:12px;'>
          <label style='font-size:13px;font-weight:600;color:var(--text-muted);display:block;margin-bottom:6px;'>
            Admin Password</label>
          <input type='password' placeholder='••••••••'
            style='width:100%;padding:10px 14px;border:1px solid var(--border);border-radius:6px;font-size:14px;'>
        </div>
        <button onclick="this.textContent='Authentication Failed';this.style.background='var(--danger)';"
          style='width:100%;padding:11px;background:var(--primary-light);color:#fff;border:none;
          border-radius:6px;font-size:15px;font-weight:600;cursor:pointer;'>
          Authenticate &amp; Download</button>
        </div>""")


@router.get("/wp-admin", tags=["honeypot"])
async def honeypot_wp_admin(request: Request, db: AsyncSession = Depends(get_db)):
    ip, blocked = await _check_blocked(request, db)
    if blocked:
        return JSONResponse({"error": "Access denied"}, status_code=403)
    await log_honeypot_request(request, db, "/wp-admin", "CMS_PROBE",
                               {"probe_type": "wordpress_probe"})
    return JSONResponse({"error": "WordPress admin: not installed on this server"}, status_code=404)


@router.get("/.env", tags=["honeypot"])
async def honeypot_dotenv(request: Request, db: AsyncSession = Depends(get_db)):
    ip, blocked = await _check_blocked(request, db)
    if blocked:
        return PlainTextResponse("Access denied", status_code=403)
    await log_honeypot_request(request, db, "/.env", "CREDENTIAL_PROBE",
                               {"probe_type": "env_file_probe"})
    return PlainTextResponse(
        "# CorpNet Production Environment\n"
        "APP_ENV=production\n"
        "DB_HOST=db.corpnet.internal.fake\n"
        "DB_PORT=5432\n"
        "DB_NAME=corpnet_prod\n"
        "DB_USER=corpnet_app\n"
        "DB_PASS=FAKE-PASSWORD-DO-NOT-USE\n"
        "API_KEY=FAKE-API-KEY-XXXX\n"
        "SECRET_KEY=FAKE-SECRET-DO-NOT-USE\n"
        "SMTP_HOST=smtp.corpnet.fake\n"
        "SMTP_PASS=FAKE-SMTP-PASS\n"
    )


@router.get("/admin/users", tags=["honeypot"])
async def honeypot_admin_users(request: Request, db: AsyncSession = Depends(get_db)):
    ip, blocked = await _check_blocked(request, db)
    if blocked:
        return _blocked_html()
    await log_honeypot_request(request, db, "/admin/users", "ADMIN_PROBE",
                               {"probe_type": "admin_users_access"})
    return _stub_html("👥 User Administration",
        """<p style='color:var(--text-muted);margin-bottom:20px;'>
        Create, edit and deactivate user accounts.</p>
        <a href='/admin' class='btn btn-outline btn-sm'>← Back to Admin</a>&nbsp;
        <a href='/employees' class='btn btn-primary btn-sm'>View All Employees</a>""")


@router.get("/admin/settings", tags=["honeypot"])
async def honeypot_admin_settings(request: Request, db: AsyncSession = Depends(get_db)):
    ip, blocked = await _check_blocked(request, db)
    if blocked:
        return _blocked_html()
    await log_honeypot_request(request, db, "/admin/settings", "ADMIN_PROBE",
                               {"probe_type": "admin_settings_access"})
    return _stub_html("🔧 System Settings",
        """<p style='color:var(--text-muted);'>Global system configuration. Changes take effect immediately.</p>
        <br><a href='/api/config' class='btn btn-outline btn-sm'>View Current Config (JSON)</a>""")
