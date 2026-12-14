# SPDX-FileCopyrightText: Copyright (C) 2025-2026 Fabrício Barros Cabral
# SPDX-License-Identifier: MIT
import random
import socket
import threading
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from typing import Generic, TypeVar, final

import pytest

from random_port.endpoint import SocketEndpoint, SyncEndpoint
from random_port.pool import PortInUseError
from random_port.port import (
    FixedPort,
    RandomPort,
    TcpPort,
    TcpRandomPort,
    UdpPort,
    UdpRandomPort,
)
from random_port.transport import Tcp, Udp

T = TypeVar("T")


@final
class Crowd(Generic[T]):
    """Concurrent callers.

    +--------------------------------------------------------+
    | A group of threads that run the same action at the     |
    | same moment, released together by a barrier, to expose |
    | races in objects shared by concurrent applications.    |
    +--------------------------------------------------------+
    """

    def __init__(self, action: Callable[[], T], total: int) -> None:
        self.__action = action
        self.__total = total

    def results(self) -> list[T]:
        barrier = threading.Barrier(self.__total, timeout=5)

        def call() -> T:
            barrier.wait()
            return self.__action()

        with ThreadPoolExecutor(max_workers=self.__total) as pool:
            futures = [pool.submit(call) for _ in range(self.__total)]
            return [future.result(timeout=10) for future in futures]


@final
class FreeNumber:
    """Free port number.

    +-----------------------------------------------------+
    | A port number the system handed out as ephemeral on |
    | localhost and released right away, so it is free.   |
    +-----------------------------------------------------+
    """

    def __init__(self, kind: socket.SocketKind) -> None:
        self.__kind = kind

    def value(self) -> int:
        with socket.socket(socket.AF_INET, self.__kind) as probe:
            probe.bind(("127.0.0.1", 0))
            return probe.getsockname()[1]


def test_tcp_random_port() -> None:
    begin = 1024
    end = 65535
    port = TcpRandomPort().value()
    assert port >= begin
    assert port <= end


def test_udp_random_port() -> None:
    begin = 1024
    end = 65535
    port = UdpRandomPort().value()
    assert port >= begin
    assert port <= end


def test_tcp_in_use() -> None:
    host = "127.0.0.1"
    busy = random.randint(2048, 9973)
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.bind((host, busy))
        port = TcpRandomPort(host, busy, busy + 1).value()
    assert port == busy + 1, (
        f"TcpRandomPort returned {port} instead of free neighbor of {busy}"
    )


def test_udp_in_use() -> None:
    host = "127.0.0.1"
    busy = random.randint(2048, 9973)
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as server:
        server.bind((host, busy))
        port = UdpRandomPort(host, busy, busy + 1).value()
    assert port == busy + 1, (
        f"UdpRandomPort returned {port} instead of free neighbor of {busy}"
    )


def test_tcp_port() -> None:
    num = FreeNumber(socket.SOCK_STREAM).value()
    port = TcpPort(num).value()
    assert port == num, f"TcpPort returned {port} instead of free port {num}"


def test_udp_port() -> None:
    num = FreeNumber(socket.SOCK_DGRAM).value()
    port = UdpPort(num).value()
    assert port == num, f"UdpPort returned {port} instead of free port {num}"


def test_tcp_random_port_never_exceeds_highest_port() -> None:
    highest = 65535
    port = max(TcpRandomPort("127.0.0.1", highest).value() for _ in range(64))
    assert port <= highest, (
        f"TcpRandomPort drew invalid port {port} beyond {highest}"
    )


def test_udp_random_port_never_exceeds_highest_port() -> None:
    highest = 65535
    port = max(UdpRandomPort("127.0.0.1", highest).value() for _ in range(64))
    assert port <= highest, (
        f"UdpRandomPort drew invalid port {port} beyond {highest}"
    )


def test_tcp_port_cannot_be_used_when_number_is_busy() -> None:
    host = "127.0.0.1"
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.bind((host, 0))
        port = server.getsockname()[1]
        with pytest.raises(PortInUseError):
            TcpPort(port, host).value()


def test_udp_port_cannot_be_used_when_number_is_busy() -> None:
    host = "127.0.0.1"
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as server:
        server.bind((host, 0))
        port = server.getsockname()[1]
        with pytest.raises(PortInUseError):
            UdpPort(port, host).value()


def test_tcp_random_port_cannot_be_drawn_when_range_is_busy() -> None:
    host = "127.0.0.1"
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.bind((host, 0))
        port = server.getsockname()[1]
        with pytest.raises(PortInUseError):
            TcpRandomPort(host, port, port).value()


def test_udp_random_port_cannot_be_drawn_when_range_is_busy() -> None:
    host = "127.0.0.1"
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as server:
        server.bind((host, 0))
        port = server.getsockname()[1]
        with pytest.raises(PortInUseError):
            UdpRandomPort(host, port, port).value()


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


def test_random_port_draws_tcp_port_within_range() -> None:
    begin = 23817
    end = 24391
    port = RandomPort(Tcp(), "127.0.0.1", begin, end).value()
    assert begin <= port <= end, (
        f"RandomPort drew TCP port {port} outside range {begin}-{end}"
    )


def test_random_port_cannot_be_drawn_when_udp_range_is_busy() -> None:
    host = "127.0.0.1"
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as server:
        server.bind((host, 0))
        port = server.getsockname()[1]
        with pytest.raises(PortInUseError):
            RandomPort(Udp(), host, port, port).value()


def test_fixed_port_returns_free_udp_number() -> None:
    host = "127.0.0.1"
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as probe:
        probe.bind((host, 0))
        num = probe.getsockname()[1]
    port = FixedPort(Udp(), num, host).value()
    assert port == num, f"FixedPort returned {port} instead of free UDP {num}"


def test_fixed_port_cannot_be_used_when_tcp_number_is_busy() -> None:
    host = "127.0.0.1"
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.bind((host, 0))
        port = server.getsockname()[1]
        with pytest.raises(PortInUseError):
            FixedPort(Tcp(), port, host).value()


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


def test_random_port_draws_ports_within_range_concurrently() -> None:
    begin = 31847
    end = 33219
    port = RandomPort(Udp(), "127.0.0.1", begin, end)
    ports = Crowd(port.value, 31).results()
    assert all(begin <= num <= end for num in ports), (
        f"RandomPort drew concurrent ports {ports} outside {begin}-{end}"
    )


def test_fixed_port_returns_number_concurrently() -> None:
    num = FreeNumber(socket.SOCK_STREAM).value()
    port = FixedPort(Tcp(), num, "127.0.0.1")
    ports = Crowd(port.value, 23).results()
    assert set(ports) == {num}, f"FixedPort lost port {num} under concurrency"


def test_tcp_random_port_draws_ports_within_range_concurrently() -> None:
    begin = 41093
    end = 42577
    port = TcpRandomPort("127.0.0.1", begin, end)
    ports = Crowd(port.value, 37).results()
    assert all(begin <= num <= end for num in ports), (
        f"TcpRandomPort drew concurrent ports {ports} outside {begin}-{end}"
    )


def test_udp_random_port_draws_ports_within_range_concurrently() -> None:
    begin = 17311
    end = 18649
    port = UdpRandomPort("127.0.0.1", begin, end)
    ports = Crowd(port.value, 41).results()
    assert all(begin <= num <= end for num in ports), (
        f"UdpRandomPort drew concurrent ports {ports} outside {begin}-{end}"
    )


def test_tcp_port_returns_number_concurrently() -> None:
    num = FreeNumber(socket.SOCK_STREAM).value()
    port = TcpPort(num, "127.0.0.1")
    ports = Crowd(port.value, 19).results()
    assert set(ports) == {num}, f"TcpPort lost port {num} under concurrency"


def test_udp_port_returns_number_concurrently() -> None:
    num = FreeNumber(socket.SOCK_DGRAM).value()
    port = UdpPort(num, "127.0.0.1")
    ports = Crowd(port.value, 27).results()
    assert set(ports) == {num}, f"UdpPort lost port {num} under concurrency"
