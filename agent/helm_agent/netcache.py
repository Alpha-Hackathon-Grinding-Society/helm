"""Keep answering when the host's DNS resolver flaps.

The agent runs on a WSL host whose DNS relay intermittently fails with "Temporary failure in
name resolution" while the network itself is up. Every such minute was a cycle the agent
could not see. This keeps the last address each host resolved to and reuses it only when a
fresh lookup fails. TLS still verifies the certificate against the hostname, so a reused
address cannot be impersonated; at worst it is out of date, and the request fails as it
would have anyway.
"""
from __future__ import annotations

import socket
import threading

_real_getaddrinfo = socket.getaddrinfo
_cache: dict[tuple, list] = {}
_lock = threading.Lock()
_installed = False


def _getaddrinfo(host, port, *args, **kwargs):
    key = (host, port, args, tuple(sorted(kwargs.items())))
    try:
        result = _real_getaddrinfo(host, port, *args, **kwargs)
    except socket.gaierror:
        with _lock:
            cached = _cache.get(key)
        if cached is not None:
            return cached
        raise
    with _lock:
        _cache[key] = result
    return result


def install() -> None:
    """Route this process's lookups through the last-known-good cache. Idempotent."""
    global _installed
    if not _installed:
        socket.getaddrinfo = _getaddrinfo
        _installed = True


def uninstall() -> None:
    """For tests."""
    global _installed
    socket.getaddrinfo = _real_getaddrinfo
    _installed = False
    with _lock:
        _cache.clear()
