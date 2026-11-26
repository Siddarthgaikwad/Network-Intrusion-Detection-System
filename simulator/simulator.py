"""
Attack Simulator — SAFE, controlled test scenarios against the LOCAL honeypot.

SAFETY RULES ENFORCED IN CODE:
  - Only localhost / 127.0.0.1 / private IP ranges are accepted as targets.
  - Public internet IPs are REJECTED.
  - This tool generates controlled HTTP requests — NOT real attacks.

Usage:
  python simulator.py --target http://localhost:8080 --scenario admin_probe
  python simulator.py --target http://localhost:8080 --scenario reconnaissance
  python simulator.py --target http://localhost:8080 --scenario login_probe
  python simulator.py --target http://localhost:8080 --scenario repeated_requests
  python simulator.py --target http://localhost:8080 --scenario high_activity
  python simulator.py --target http://localhost:8080 --scenario full_demo
"""
import argparse
import ipaddress
import sys
import time
from urllib.parse import urlparse
import httpx
from scenarios import (
    scenario_login_probe,
    scenario_admin_probe,
    scenario_reconnaissance,
    scenario_repeated_requests,
    scenario_high_activity,
    scenario_full_demo,
)

SCENARIOS = {
    "login_probe": scenario_login_probe,
    "admin_probe": scenario_admin_probe,
    "reconnaissance": scenario_reconnaissance,
    "repeated_requests": scenario_repeated_requests,
    "high_activity": scenario_high_activity,
    "full_demo": scenario_full_demo,
}

PRIVATE_RANGES = [
    ipaddress.IPv4Network("10.0.0.0/8"),
    ipaddress.IPv4Network("172.16.0.0/12"),
    ipaddress.IPv4Network("192.168.0.0/16"),
    ipaddress.IPv4Network("127.0.0.0/8"),
    ipaddress.IPv6Network("::1/128"),
]


def is_safe_target(url: str) -> bool:
    """Reject any target that is not localhost or a private IP."""
    try:
        parsed = urlparse(url)
        host = parsed.hostname or ""

        # Allow hostnames
        if host in ("localhost", "127.0.0.1", "::1"):
            return True

        # Check if it's an IP address in a private range
        try:
            addr = ipaddress.ip_address(host)
            if addr.is_loopback or addr.is_link_local:
                return True
            for net in PRIVATE_RANGES:
                if addr in net:
                    return True
            # Not private — reject
            return False
        except ValueError:
            # It's a hostname, not IP — only allow localhost variants
            return host in ("localhost",)
    except Exception:
        return False


def make_request(client: httpx.Client, method: str, url: str, **kwargs) -> dict:
    """Make a single HTTP request and return result summary."""
    try:
        resp = client.request(method, url, timeout=10.0, **kwargs)
        return {
            "status": resp.status_code,
            "url": url,
            "method": method,
            "ok": True,
        }
    except httpx.ConnectError:
        return {"status": 0, "url": url, "method": method, "ok": False,
                "error": "Connection refused — is the honeypot running?"}
    except Exception as e:
        return {"status": 0, "url": url, "method": method, "ok": False, "error": str(e)}


def print_result(result: dict):
    status = result.get("status", 0)
    url = result.get("url", "")
    method = result.get("method", "GET")
    if not result.get("ok"):
        print(f"  [ERR] {method} {url} -- ERROR: {result.get('error', 'unknown')}")
    elif status == 403:
        print(f"  [BLOCKED] {method} {url} -> {status} BLOCKED (IP successfully blocked!)")
    elif status == 401:
        print(f"  [401]  {method} {url} -> {status} Unauthorized (credentials rejected)")
    else:
        print(f"  [OK]   {method} {url} -> {status}")



def run_scenario(target: str, scenario_name: str, delay: float = 0.3, spoof_ip: str = None):
    print(f"\n{'='*60}")
    print(f"  SCENARIO: {scenario_name.upper().replace('_', ' ')}")
    print(f"  Target:   {target}")
    if spoof_ip:
        print(f"  Spoofed IP: {spoof_ip}")
    print(f"  Note: Safe simulation - controlled requests to local honeypot")
    print(f"{'='*60}\n")

    scenario_fn = SCENARIOS[scenario_name]
    requests_to_make = scenario_fn(target)

    headers = {
        "User-Agent": "SimulatedAttacker/1.0 (college-demo-safe)",
        "X-Simulator": "NIDS-Demo",
    }
    if spoof_ip:
        headers["X-Forwarded-For"] = spoof_ip

    with httpx.Client(
        headers=headers,
        follow_redirects=True,
    ) as client:
        for i, req in enumerate(requests_to_make, 1):
            method = req.get("method", "GET")
            url = req.get("url", target)
            kwargs = {k: v for k, v in req.items() if k not in ("method", "url")}
            print(f"  [{i:02d}] Sending {method} {url}")
            result = make_request(client, method, url, **kwargs)
            print_result(result)
            time.sleep(delay)

    print(f"\nScenario '{scenario_name}' complete. Check the dashboard for events.\n")


def main():
    parser = argparse.ArgumentParser(
        description="Safe attack simulator for the NIDS honeypot demo (localhost only)"
    )
    parser.add_argument(
        "--target",
        default="http://localhost:8080",
        help="Honeypot target URL (must be localhost or private IP)",
    )
    parser.add_argument(
        "--scenario",
        choices=list(SCENARIOS.keys()),
        default="reconnaissance",
        help="Attack scenario to simulate",
    )
    parser.add_argument(
        "--delay",
        type=float,
        default=0.3,
        help="Delay in seconds between requests",
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="List available scenarios",
    )
    parser.add_argument(
        "--ip",
        type=str,
        default=None,
        help="Spoof source IP address (e.g. 192.168.1.50) to show multiple attackers on the dashboard",
    )
    args = parser.parse_args()

    if args.list:
        print("\nAvailable scenarios:")
        for name in SCENARIOS:
            print(f"  {name}")
        return

    # SAFETY CHECK - reject non-private targets
    if not is_safe_target(args.target):
        print(
            f"\n[SAFETY VIOLATION] Target '{args.target}' is not localhost or a private IP.\n"
            "This simulator only works against local/private lab honeypots.\n"
            "Use --target http://localhost:8080\n"
        )
        sys.exit(1)

    run_scenario(args.target, args.scenario, args.delay, args.ip)


if __name__ == "__main__":
    main()
