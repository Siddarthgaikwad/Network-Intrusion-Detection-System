"""
Scenario definitions for the safe attack simulator.

Each function returns a list of request dicts: {method, url, ...}
All requests target the local honeypot only.
"""


def scenario_login_probe(base_url: str) -> list:
    """Simulate an attacker trying to probe the login endpoint."""
    return [
        {"method": "GET", "url": f"{base_url}/login"},
        {"method": "POST", "url": f"{base_url}/login",
         "json": {"username": "admin", "password": "admin123"}},
        {"method": "POST", "url": f"{base_url}/login",
         "json": {"username": "root", "password": "password"}},
        {"method": "POST", "url": f"{base_url}/login",
         "json": {"username": "administrator", "password": "123456"}},
        {"method": "POST", "url": f"{base_url}/login",
         "json": {"username": "testadmin", "password": "test"}},
    ]


def scenario_admin_probe(base_url: str) -> list:
    """Simulate an attacker accessing the admin panel."""
    return [
        {"method": "GET", "url": f"{base_url}/"},
        {"method": "GET", "url": f"{base_url}/robots.txt"},
        {"method": "GET", "url": f"{base_url}/admin"},
        {"method": "GET", "url": f"{base_url}/admin"},
        {"method": "GET", "url": f"{base_url}/admin"},
    ]


def scenario_reconnaissance(base_url: str) -> list:
    """Simulate broad endpoint reconnaissance."""
    endpoints = [
        "/",
        "/login",
        "/admin",
        "/dashboard",
        "/api/users",
        "/api/config",
        "/api/servers",
        "/api/logs",
        "/api/keys",
        "/robots.txt",
        "/.env",
        "/backup",
        "/wp-admin",
    ]
    return [{"method": "GET", "url": f"{base_url}{ep}"} for ep in endpoints]


def scenario_repeated_requests(base_url: str) -> list:
    """Simulate repeated requests to trigger escalating severity."""
    return [
        {"method": "GET", "url": f"{base_url}/admin"}
        for _ in range(10)
    ]


def scenario_high_activity(base_url: str) -> list:
    """Simulate high-activity attacker — many mixed requests."""
    reqs = []
    for i in range(5):
        reqs.extend([
            {"method": "GET", "url": f"{base_url}/admin"},
            {"method": "GET", "url": f"{base_url}/api/config"},
            {"method": "POST", "url": f"{base_url}/login",
             "json": {"username": f"user{i}", "password": "pass"}},
            {"method": "GET", "url": f"{base_url}/api/users"},
        ])
    return reqs


def scenario_full_demo(base_url: str) -> list:
    """
    Full demonstration scenario covering the complete workflow:
    browse → probe auth → access admin → exfil attempt → get blocked.
    """
    return [
        # Phase 1: Initial reconnaissance
        {"method": "GET", "url": f"{base_url}/"},
        {"method": "GET", "url": f"{base_url}/robots.txt"},

        # Phase 2: Login probing
        {"method": "GET", "url": f"{base_url}/login"},
        {"method": "POST", "url": f"{base_url}/login",
         "json": {"username": "admin", "password": "admin"}},
        {"method": "POST", "url": f"{base_url}/login",
         "json": {"username": "root", "password": "toor"}},

        # Phase 3: Admin access
        {"method": "GET", "url": f"{base_url}/admin"},

        # Phase 4: Data exfiltration attempt
        {"method": "GET", "url": f"{base_url}/api/users"},
        {"method": "GET", "url": f"{base_url}/api/config"},
        {"method": "GET", "url": f"{base_url}/api/keys"},

        # Phase 5: More probing (should trigger block)
        {"method": "GET", "url": f"{base_url}/api/logs"},
        {"method": "GET", "url": f"{base_url}/.env"},

        # Phase 6: Attempt after expected block
        {"method": "GET", "url": f"{base_url}/admin"},
        {"method": "GET", "url": f"{base_url}/api/config"},
    ]
