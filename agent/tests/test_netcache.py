"""A flapping resolver must not blind the agent to a host it has already resolved."""

import socket

import pytest

from helm_agent import netcache

ADDR = [(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("203.0.113.7", 443))]


@pytest.fixture
def resolver(monkeypatch):
    state = {"up": True, "calls": 0}

    def fake(host, port, *args, **kwargs):
        state["calls"] += 1
        if not state["up"]:
            raise socket.gaierror(-3, "Temporary failure in name resolution")
        return ADDR

    monkeypatch.setattr(netcache, "_real_getaddrinfo", fake)
    netcache.install()
    yield state
    netcache.uninstall()


def test_a_failed_lookup_reuses_the_last_good_address(resolver):
    assert socket.getaddrinfo("rpc.example", 443) == ADDR
    resolver["up"] = False
    assert socket.getaddrinfo("rpc.example", 443) == ADDR
    assert resolver["calls"] == 2, "a fresh lookup is always tried first"


def test_a_host_never_resolved_still_fails(resolver):
    resolver["up"] = False
    with pytest.raises(socket.gaierror):
        socket.getaddrinfo("never.example", 443)


def test_install_is_idempotent(resolver):
    netcache.install()
    assert socket.getaddrinfo is netcache._getaddrinfo
