# SPDX-FileCopyrightText: Copyright (C) 2025-2026 Fabrício Barros Cabral
# SPDX-License-Identifier: MIT
import socket
import threading

from random_port.endpoint import SocketEndpoint, SyncEndpoint
from tests.fixture import Crowd, FreeNumber


def test_tcp_endpoint_is_not_free_when_port_is_bound() -> None:
    host = "127.0.0.1"
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.bind((host, 0))
        port = server.getsockname()[1]
        free = SocketEndpoint(host, port, socket.SOCK_STREAM).free()
    assert not free, f"SocketEndpoint claimed bound port {port} is free"


def test_tcp_endpoint_is_free_when_port_is_unbound() -> None:
    host = "127.0.0.1"
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
        probe.bind((host, 0))
        port = probe.getsockname()[1]
    free = SocketEndpoint(host, port, socket.SOCK_STREAM).free()
    assert free, f"SocketEndpoint claimed unbound port {port} is busy"


def test_udp_endpoint_is_not_free_when_port_is_bound() -> None:
    host = "127.0.0.1"
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as server:
        server.bind((host, 0))
        port = server.getsockname()[1]
        free = SocketEndpoint(host, port, socket.SOCK_DGRAM).free()
    assert not free, f"SocketEndpoint claimed bound port {port} is free"


def test_udp_endpoint_is_free_when_port_is_unbound() -> None:
    host = "127.0.0.1"
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as probe:
        probe.bind((host, 0))
        port = probe.getsockname()[1]
    free = SocketEndpoint(host, port, socket.SOCK_DGRAM).free()
    assert free, f"SocketEndpoint claimed unbound port {port} is busy"


def test_sync_endpoint_is_free_for_concurrent_probes() -> None:
    num = FreeNumber(socket.SOCK_STREAM).value()
    endpoint = SyncEndpoint(
        SocketEndpoint("127.0.0.1", num, socket.SOCK_STREAM),
        threading.Lock(),
    )
    frees = Crowd(endpoint.free, 29).results()
    assert all(frees), f"SyncEndpoint claimed free port {num} is busy"


def test_sync_endpoint_is_not_free_when_port_is_bound() -> None:
    host = "127.0.0.1"
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as server:
        server.bind((host, 0))
        port = server.getsockname()[1]
        free = SyncEndpoint(
            SocketEndpoint(host, port, socket.SOCK_DGRAM), threading.Lock()
        ).free()
    assert not free, f"SyncEndpoint claimed bound port {port} is free"
