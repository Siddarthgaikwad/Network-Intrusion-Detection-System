"""
Tests: Detection engine rules (pure unit tests — no DB required).
"""
import pytest
from app.detection.rules import calculate_severity, should_block


class TestCalculateSeverity:

    def test_first_interaction_medium(self):
        severity, reason = calculate_severity(
            request_count=1, unique_endpoints=1,
            endpoint="/", event_type="HONEYPOT_INTERACTION"
        )
        assert severity in ("LOW", "MEDIUM")
        assert "honeypot" in reason.lower()

    def test_sensitive_endpoint_raises_severity(self):
        severity, reason = calculate_severity(
            request_count=1, unique_endpoints=1,
            endpoint="/api/config", event_type="CONFIG_PROBE"
        )
        assert severity in ("HIGH", "CRITICAL")
        assert "/api/config" in reason

    def test_auth_probe_raises_severity(self):
        severity, reason = calculate_severity(
            request_count=1, unique_endpoints=1,
            endpoint="/login", event_type="AUTH_PROBE"
        )
        assert severity in ("MEDIUM", "HIGH", "CRITICAL")
        assert "auth" in reason.lower() or "login" in reason.lower()

    def test_high_request_count_raises_severity(self):
        severity, reason = calculate_severity(
            request_count=15, unique_endpoints=2,
            endpoint="/", event_type="HONEYPOT_INTERACTION"
        )
        assert severity in ("HIGH", "CRITICAL")

    def test_reconnaissance_pattern(self):
        severity, reason = calculate_severity(
            request_count=5, unique_endpoints=8,
            endpoint="/api/users", event_type="DATA_EXFIL_PROBE"
        )
        assert severity == "CRITICAL"
        assert "reconnaissance" in reason.lower() or "exfil" in reason.lower()

    def test_credential_probe(self):
        severity, reason = calculate_severity(
            request_count=1, unique_endpoints=1,
            endpoint="/.env", event_type="CREDENTIAL_PROBE"
        )
        assert severity in ("HIGH", "CRITICAL")


class TestShouldBlock:

    def test_critical_severity_always_blocks(self):
        assert should_block(request_count=1, severity="CRITICAL", threshold=3) is True

    def test_high_severity_above_threshold_blocks(self):
        assert should_block(request_count=5, severity="HIGH", threshold=3) is True

    def test_high_severity_below_threshold_no_block(self):
        assert should_block(request_count=1, severity="HIGH", threshold=3) is False

    def test_medium_below_threshold_no_block(self):
        assert should_block(request_count=1, severity="MEDIUM", threshold=3) is False

    def test_many_requests_trigger_block(self):
        assert should_block(request_count=10, severity="MEDIUM", threshold=3) is True
