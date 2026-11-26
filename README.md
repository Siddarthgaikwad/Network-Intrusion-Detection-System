# 🛡 Network Intrusion Detection System
### Honeypot-Based Deception with Automated IP Blocking

> **Academic Cybersecurity Project** — Safe, isolated lab demonstration  
> Built for college demonstration. All testing is performed against localhost.

---

## 📋 Problem Statement

Traditional Intrusion Detection Systems rely on **known attack signatures** to identify threats. This approach fails against:
- Zero-day attacks
- Novel reconnaissance techniques  
- Low-and-slow probing that doesn't match patterns

## 💡 Solution: Deception-Based Detection

This project implements a **honeypot-based** detection approach:

> "If there is no legitimate reason to access the honeypot, any access is suspicious."

This completely eliminates signature dependency — **the interaction itself is the indicator of compromise.**

---

## 🎯 Four Project Objectives

| # | Objective | Implementation |
|---|-----------|---------------|
| 1 | Honeypot decoy system | FastAPI server on port 8080 with 13 realistic fake endpoints |
| 2 | Real-time logging | Every interaction captured → SQLite via SQLAlchemy → SSE broadcast |
| 3 | Signature-independent detection | Rule engine scores behavior (count, endpoints, type) — no signatures |
| 4 | Automated IP blocking | Simulation mode: DB-level block → rejected with 403 immediately |

---

## 🏗 Architecture

```
Attacker / Test Client
        ↓
  Honeypot (port 8080) ←── Decoy endpoints: /login /admin /api/config etc.
        ↓
  Honeypot Logger ──────── Extracts IP, method, endpoint, user-agent
        ↓
  Detection Engine ─────── Scores severity (LOW/MEDIUM/HIGH/CRITICAL)
        ↓
  Blocking Manager ──────── Simulation: adds to blocked_ips table
        ↓
  SQLite Database ──────── Persists security_events + blocked_ips
        ↓
  SSE Stream ────────────── Broadcasts to dashboard in real-time
        ↓
  React Dashboard ──────── Live updates, charts, alerts, IP investigation
```

### Component Map

```
backend/app/
├── main.py              ← FastAPI API server (port 8000)
├── config.py            ← Env-based settings
├── database.py          ← Async SQLAlchemy + SQLite
├── models/
│   ├── security_event.py    ← Event schema
│   ├── blocked_ip.py        ← Block record schema
│   └── system_log.py        ← Audit log schema
├── honeypot/
│   ├── server.py        ← Standalone FastAPI (port 8080)
│   ├── endpoints.py     ← All 13 decoy routes
│   ├── logger.py        ← Full pipeline orchestrator
│   └── events.py        ← SSE broadcaster
├── detection/
│   ├── engine.py        ← DB-aware severity calculator
│   └── rules.py         ← Pure severity/blocking rules
└── blocking/
    └── manager.py       ← Safe simulation blocker

frontend/src/
├── App.jsx              ← Router + providers
├── pages/
│   ├── Dashboard.jsx    ← Main SOC dashboard
│   ├── Events.jsx       ← Event table with filters
│   ├── Threats.jsx      ← HIGH/CRITICAL view
│   ├── BlockedIPs.jsx   ← Block management
│   ├── Honeypot.jsx     ← Honeypot status & rules
│   ├── Analytics.jsx    ← Multi-chart analytics
│   ├── Settings.jsx     ← Admin controls
│   └── IPDetail.jsx     ← IP investigation
├── components/
│   ├── Sidebar.jsx      ← Navigation + status
│   ├── TopBar.jsx       ← Header bar
│   ├── Badges.jsx       ← Severity/status chips
│   ├── EventModal.jsx   ← Event detail popup
│   └── LiveAlerts.jsx   ← Slide-in notifications
├── hooks/useSSE.js      ← SSE subscription
├── context/AlertContext.jsx ← Alert state
└── services/api.js      ← All API calls

simulator/
├── simulator.py         ← CLI simulator (localhost only)
└── scenarios.py         ← Attack scenario definitions
```

---

## 🛠 Technology Stack

| Layer | Technology |
|-------|-----------|
| Backend API | Python 3.12, FastAPI |
| Honeypot | FastAPI (isolated, port 8080) |
| Database | SQLite + SQLAlchemy (async) |
| ORM | SQLAlchemy 2.0 async |
| Frontend | React 18, Vite |
| Charts | Recharts |
| Icons | Lucide React |
| HTTP Client | Axios |
| Real-time | Server-Sent Events (SSE) |
| Testing | pytest + pytest-asyncio |
| Container | Docker + Docker Compose |

---

## 🚀 Installation & Setup

### Prerequisites
- Python 3.10+
- Node.js 18+
- npm 9+

### 1. Clone / Open Project

```bash
cd "CNS project"
```

### 2. Create Environment File

```bash
copy .env.example .env
```

### 3. Install Backend Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 4. Install Frontend Dependencies

```bash
cd frontend
npm install --legacy-peer-deps
```

---

## ▶ Running the System

Open **3 separate terminal windows**.

### Terminal 1 — Backend API (port 8000)

```bash
cd backend
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### Terminal 2 — Honeypot Server (port 8080)

```bash
cd backend
python -m uvicorn app.honeypot.server:honeypot_app --host 0.0.0.0 --port 8080 --reload
```

### Terminal 3 — Frontend Dashboard (port 5173)

```bash
cd frontend
npm run dev
```

**Open:** http://localhost:5173

### API Documentation

http://localhost:8000/docs

---

## 🎭 Demo Scenarios

Install httpx for simulator:
```bash
pip install httpx
```

Run from the `simulator/` directory:

```bash
cd simulator

# Full end-to-end demo (recommended for presentation)
python simulator.py --target http://localhost:8080 --scenario full_demo

# Login probing
python simulator.py --target http://localhost:8080 --scenario login_probe

# Admin panel access
python simulator.py --target http://localhost:8080 --scenario admin_probe

# Broad reconnaissance (triggers CRITICAL + block)
python simulator.py --target http://localhost:8080 --scenario reconnaissance

# Repeated requests
python simulator.py --target http://localhost:8080 --scenario repeated_requests

# High activity (many mixed requests)
python simulator.py --target http://localhost:8080 --scenario high_activity
```

---

## 📋 Step-by-Step Demo Flow

1. Start all 3 services (above)
2. Open http://localhost:5173 — confirm all status indicators show ACTIVE
3. Run: `python simulator.py --scenario full_demo`
4. Watch the dashboard update in real-time:
   - Events appear in the table
   - Severity escalates with each request
   - Sliding alerts appear for HIGH/CRITICAL events
   - IP is added to Blocked IPs after threshold
   - Subsequent requests from that IP return 403
5. Click any IP to see the investigation page
6. Click any event row to see full event details
7. Go to Analytics to see charts
8. Export logs from Settings or Events page

---

## 🔌 REST API Reference

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/health` | System health status |
| GET | `/api/events` | List events (paginated) |
| GET | `/api/events/recent` | Last N events |
| GET | `/api/events/{id}` | Single event detail |
| GET | `/api/events/export?format=csv` | Export CSV/JSON |
| DELETE | `/api/events/clear` | Clear all events |
| GET | `/api/dashboard/stats` | Aggregated metrics |
| GET | `/api/dashboard/timeline` | Events over time |
| GET | `/api/dashboard/stream` | SSE live stream |
| GET | `/api/blocked-ips` | List blocked IPs |
| POST | `/api/blocked-ips/{ip}/unblock` | Unblock IP |
| DELETE | `/api/blocked-ips/clear` | Clear all blocks |
| GET | `/api/ips/{ip}` | IP investigation |
| GET | `/api/ips/{ip}/events` | IP event history |

---

## 🗄 Database Schema

### `security_events`

| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER PK | Auto-increment |
| source_ip | VARCHAR(45) | Attacker IP address |
| timestamp | DATETIME | UTC timestamp |
| method | VARCHAR(10) | HTTP method |
| endpoint | VARCHAR(512) | Requested path |
| user_agent | TEXT | Browser/tool string |
| event_type | VARCHAR(64) | Type of probe |
| severity | VARCHAR(16) | LOW/MEDIUM/HIGH/CRITICAL |
| detection_reason | TEXT | Why it was flagged |
| status | VARCHAR(32) | DETECTED / BLOCKED |
| blocked | BOOLEAN | Whether IP was blocked |
| request_count | INTEGER | IP's running total |
| metadata | TEXT | JSON: headers, params |

### `blocked_ips`

| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER PK | Auto-increment |
| ip_address | VARCHAR(45) | Blocked IP |
| blocked_at | DATETIME | Block time |
| reason | TEXT | Detection reason |
| status | VARCHAR(16) | ACTIVE/UNBLOCKED/EXPIRED |
| expires_at | DATETIME | Auto-expiry time |
| unblocked_at | DATETIME | Manual unblock time |

---

## 🧪 Running Tests

```bash
cd backend
python -m pytest tests/ -v
```

Expected output:
```
tests/test_detection.py    - 10 passed
tests/test_api.py          - 10 passed
tests/test_blocking.py     - 8 passed
```

---

## 🐳 Docker (Optional)

```bash
# From project root
docker compose up --build
```

- Backend + Honeypot: http://localhost:8000 and :8080
- Frontend: http://localhost:5173

---

## ⚠ Safety Considerations

- **Simulation mode is the default** — no OS/firewall changes are made
- The simulator enforces localhost/private IP targets only
- The honeypot contains **zero real data** — all credentials and configs are fake
- The system never scans external networks
- No real commands are executed from attacker input
- All database queries use SQLAlchemy parameterized statements

---

## 🔍 Detection Engine Explained

**Signature-Independent Logic:**

```
score = 0

+1  → Any honeypot interaction (baseline)
+3  → Sensitive endpoint (/api/config, /.env, /api/keys, /admin)
+2  → Authentication probing (/login)
+3  → Credential/config/data exfil probe (event type)
+1  → 2+ requests from same IP
+2  → 5+ requests from same IP
+4  → 10+ requests (high frequency)
+3  → 3+ unique endpoints (reconnaissance pattern)

score ≥ 10 → CRITICAL
score ≥  6 → HIGH
score ≥  3 → MEDIUM
score <  3 → LOW

Blocking:
  CRITICAL severity → block immediately
  HIGH + count ≥ threshold → block
  count ≥ 2×threshold → block
```

---

## 🚀 Future Enhancements

1. **WebSocket support** — lower latency than SSE
2. **GeoIP mapping** — show attacker geography
3. **Email/Slack alerts** — notify admin on CRITICAL
4. **Threat scoring over time** — weighted historical scoring
5. **Multiple honeypot personas** — SSH, FTP, database decoys
6. **Rate limiting on backend API** — protect the monitoring API itself
7. **Authentication for dashboard** — prevent unauthorized access to logs
8. **Machine learning** — anomaly detection on traffic patterns

---

## 📚 Known Limitations

- SQLite is single-writer; under extreme load, use PostgreSQL
- SSE reconnects every 5s on disconnect — brief gap is possible
- Blocking is simulation-only; no actual network-level enforcement in demo
- IP extraction trusts X-Forwarded-For header (suitable for lab, not production)
- No authentication on the backend API (suitable for isolated demo only)

---

## 👨‍💻 How Each Objective Is Met

**Objective 1 — Honeypot Decoy:**  
`backend/app/honeypot/endpoints.py` — 13 realistic decoy endpoints on port 8080. All data is fake. No real assets at risk.

**Objective 2 — Real-Time Logging:**  
`backend/app/honeypot/logger.py` — every request extracts IP, timestamp, method, endpoint, user-agent, and stores a `SecurityEvent` record. SSE broadcasts to the dashboard instantly.

**Objective 3 — Signature-Independent Detection:**  
`backend/app/detection/rules.py` — no signature matching. Detection is based purely on behavioral patterns (request count, endpoint sensitivity, probe type, recon pattern).

**Objective 4 — Automated IP Blocking:**  
`backend/app/blocking/manager.py` — detects when threshold is exceeded, writes to `blocked_ips`, and all subsequent requests from that IP receive 403 immediately.
