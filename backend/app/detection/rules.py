"""
Detection rules — pure functions, no external dependencies.

OBJECTIVE 3: Signature-independent detection.

The fundamental rule is:
  ANY interaction with the honeypot = suspicious.

Additional rules escalate severity based on behavior patterns.
"""
from typing import Tuple

# Endpoints that indicate higher intent/risk
SENSITIVE_ENDPOINTS = {
    "/admin", "/api/config", "/api/keys", "/api/users",
    "/.env", "/backup", "/wp-admin", "/api/logs",
}

AUTH_ENDPOINTS = {"/login", "/wp-admin"}
RECON_THRESHOLD = 3  # unique endpoints = reconnaissance pattern


def calculate_severity(
    request_count: int,
    unique_endpoints: int,
    endpoint: str,
    event_type: str,
) -> Tuple[str, str]:
    """
    Returns (severity_level, detection_reason).
    Pure function — no I/O.
    """
    reasons = []
    score = 0

    # Base rule: Any honeypot interaction is suspicious
    reasons.append("Interaction with honeypot decoy system")
    score += 1

    # Sensitive endpoint accessed
    if endpoint in SENSITIVE_ENDPOINTS:
        score += 3
        reasons.append(f"Sensitive decoy endpoint accessed: {endpoint}")

    # Authentication probing
    if event_type in ("AUTH_PROBE",) or endpoint in AUTH_ENDPOINTS:
        score += 2
        reasons.append("Authentication endpoint probing detected")

    # Credential / config exfiltration attempt
    if event_type in ("CREDENTIAL_PROBE", "CONFIG_PROBE", "DATA_EXFIL_PROBE"):
        score += 3
        reasons.append(f"Potential data exfiltration probe: {event_type}")

    # Repeated requests from same IP
    if request_count >= 10:
        score += 4
        reasons.append(f"High-frequency requests ({request_count} total from this IP)")
    elif request_count >= 5:
        score += 2
        reasons.append(f"Repeated requests ({request_count} from this IP)")
    elif request_count >= 2:
        score += 1
        reasons.append(f"Multiple requests ({request_count} from this IP)")

    # Multi-endpoint reconnaissance
    if unique_endpoints >= RECON_THRESHOLD:
        score += 3
        reasons.append(f"Reconnaissance pattern: {unique_endpoints} unique endpoints probed")

    # Map score → severity
    if score >= 9:
        severity = "CRITICAL"
    elif score >= 5:
        severity = "HIGH"
    elif score >= 3:
        severity = "MEDIUM"
    else:
        severity = "LOW"

    return severity, " | ".join(reasons)


def should_block(request_count: int, severity: str, threshold: int) -> bool:
    """
    Decide whether to block the IP.
    Blocking threshold is configurable via settings.
    """
    if severity == "CRITICAL":
        return True
    if severity == "HIGH" and request_count >= threshold:
        return True
    if request_count >= threshold * 2:
        return True
    return False
