"""
Tests: Blocking manager (simulation mode).
"""
import pytest
from datetime import datetime, timezone
from app.blocking.manager import BlockingManager, _is_private_or_loopback


class TestPrivateIPCheck:

    def test_localhost_is_private(self):
        assert _is_private_or_loopback("127.0.0.1") is True

    def test_loopback_ipv6(self):
        assert _is_private_or_loopback("::1") is True

    def test_private_192(self):
        assert _is_private_or_loopback("192.168.1.100") is True

    def test_private_10(self):
        assert _is_private_or_loopback("10.0.0.1") is True

    def test_public_ip_not_private(self):
        assert _is_private_or_loopback("8.8.8.8") is False

    def test_public_ip_not_private_2(self):
        assert _is_private_or_loopback("1.1.1.1") is False


@pytest.mark.asyncio
async def test_block_ip(db_session):
    manager = BlockingManager()
    blocked = await manager.block_ip("192.168.1.100", "Test block", db_session)
    assert blocked is True


@pytest.mark.asyncio
async def test_is_blocked_after_block(db_session):
    manager = BlockingManager()
    await manager.block_ip("192.168.1.200", "Test block", db_session)
    is_blocked = await manager.is_blocked("192.168.1.200", db_session)
    assert is_blocked is True


@pytest.mark.asyncio
async def test_is_not_blocked_fresh_ip(db_session):
    manager = BlockingManager()
    is_blocked = await manager.is_blocked("192.168.1.250", db_session)
    assert is_blocked is False


@pytest.mark.asyncio
async def test_unblock_ip(db_session):
    manager = BlockingManager()
    await manager.block_ip("192.168.1.50", "Test block", db_session)
    assert await manager.is_blocked("192.168.1.50", db_session) is True
    await manager.unblock_ip("192.168.1.50", db_session)
    assert await manager.is_blocked("192.168.1.50", db_session) is False


@pytest.mark.asyncio
async def test_block_unknown_ip_rejected(db_session):
    manager = BlockingManager()
    result = await manager.block_ip("unknown", "test", db_session)
    assert result is False


@pytest.mark.asyncio
async def test_double_block_is_idempotent(db_session):
    manager = BlockingManager()
    r1 = await manager.block_ip("192.168.1.75", "First", db_session)
    r2 = await manager.block_ip("192.168.1.75", "Second", db_session)
    assert r1 is True
    assert r2 is True  # Still blocked
