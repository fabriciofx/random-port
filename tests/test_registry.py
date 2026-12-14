# SPDX-FileCopyrightText: Copyright (C) 2025-2026 Fabrício Barros Cabral
# SPDX-License-Identifier: MIT
import socket
import threading

from random_port.registry import MemoryRegistry
from tests.fixture import Crowd


def test_memory_registry_claims_unclaimed_port() -> None:
    registry = MemoryRegistry(set(), threading.Lock())
    claim = registry.claim(28417, socket.SOCK_STREAM)
    assert claim, "MemoryRegistry refused to claim an unclaimed port 28417"


def test_memory_registry_cannot_claim_port_twice() -> None:
    registry = MemoryRegistry(set(), threading.Lock())
    registry.claim(39126, socket.SOCK_DGRAM)
    claim = registry.claim(39126, socket.SOCK_DGRAM)
    assert not claim, "MemoryRegistry handed out port 39126 twice"


def test_memory_registry_keeps_tcp_and_udp_claims_apart() -> None:
    registry = MemoryRegistry(set(), threading.Lock())
    registry.claim(17643, socket.SOCK_STREAM)
    claim = registry.claim(17643, socket.SOCK_DGRAM)
    assert claim, "MemoryRegistry mixed TCP and UDP claims of port 17643"


def test_memory_registry_grants_port_to_one_concurrent_claimer() -> None:
    registry = MemoryRegistry(set(), threading.Lock())
    claims = Crowd(lambda: registry.claim(44871, socket.SOCK_STREAM), 29)
    winners = claims.results().count(True)
    assert winners == 1, (
        f"MemoryRegistry granted port 44871 to {winners} claimers"
    )
