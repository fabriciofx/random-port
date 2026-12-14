# SPDX-FileCopyrightText: Copyright (C) 2025-2026 Fabrício Barros Cabral
# SPDX-License-Identifier: MIT
import random
import socket

import pytest

from random_port.port import (
    FixedPort,
    PortInUseError,
    RandomPort,
    RandomTcpPort,
    RandomUdpPort,
    SafePort,
    TcpPort,
    UdpPort,
)
from random_port.transport import Tcp, Udp
from tests.fixture import Crowd, FreeNumber


def test_random_tcp_port() -> None:
    begin = 1024
    end = 65535
    port = RandomTcpPort().value()
    assert port >= begin
    assert port <= end


def test_random_udp_port() -> None:
    begin = 1024
    end = 65535
    port = RandomUdpPort().value()
    assert port >= begin
    assert port <= end


def test_tcp_in_use() -> None:
    host = "127.0.0.1"
    busy = random.randint(2048, 9973)
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.bind((host, busy))
        port = RandomTcpPort(host, busy, busy + 1).value()
    assert port == busy + 1, (
        f"RandomTcpPort returned {port} instead of free neighbor of {busy}"
    )


def test_udp_in_use() -> None:
    host = "127.0.0.1"
    busy = random.randint(2048, 9973)
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as server:
        server.bind((host, busy))
        port = RandomUdpPort(host, busy, busy + 1).value()
    assert port == busy + 1, (
        f"RandomUdpPort returned {port} instead of free neighbor of {busy}"
    )


def test_tcp_port() -> None:
    num = FreeNumber(socket.SOCK_STREAM).value()
    port = TcpPort(num).value()
    assert port == num, f"TcpPort returned {port} instead of free port {num}"


def test_udp_port() -> None:
    num = FreeNumber(socket.SOCK_DGRAM).value()
    port = UdpPort(num).value()
    assert port == num, f"UdpPort returned {port} instead of free port {num}"


def test_random_tcp_port_never_exceeds_highest_port() -> None:
    highest = 65535
    port = RandomTcpPort("127.0.0.1", highest).value()
    assert port <= highest, (
        f"RandomTcpPort drew invalid port {port} beyond {highest}"
    )


def test_random_udp_port_never_exceeds_highest_port() -> None:
    highest = 65535
    port = RandomUdpPort("127.0.0.1", highest).value()
    assert port <= highest, (
        f"RandomUdpPort drew invalid port {port} beyond {highest}"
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


def test_random_tcp_port_cannot_be_drawn_when_range_is_busy() -> None:
    host = "127.0.0.1"
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.bind((host, 0))
        port = server.getsockname()[1]
        with pytest.raises(PortInUseError):
            RandomTcpPort(host, port, port).value()


def test_random_udp_port_cannot_be_drawn_when_range_is_busy() -> None:
    host = "127.0.0.1"
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as server:
        server.bind((host, 0))
        port = server.getsockname()[1]
        with pytest.raises(PortInUseError):
            RandomUdpPort(host, port, port).value()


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


def test_random_tcp_port_draws_ports_within_range_concurrently() -> None:
    begin = 41093
    end = 42577
    port = RandomTcpPort("127.0.0.1", begin, end)
    ports = Crowd(port.value, 37).results()
    assert all(begin <= num <= end for num in ports), (
        f"RandomTcpPort drew concurrent ports {ports} outside {begin}-{end}"
    )


def test_random_udp_port_draws_ports_within_range_concurrently() -> None:
    begin = 17311
    end = 18649
    port = RandomUdpPort("127.0.0.1", begin, end)
    ports = Crowd(port.value, 41).results()
    assert all(begin <= num <= end for num in ports), (
        f"RandomUdpPort drew concurrent ports {ports} outside {begin}-{end}"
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


def test_random_tcp_port_draws_distinct_ports_concurrently() -> None:
    port = RandomTcpPort("127.0.0.1", 26311, 26357)
    ports = Crowd(port.value, 23).results()
    assert len(set(ports)) == len(ports), (
        f"RandomTcpPort handed out repeated ports {sorted(ports)}"
    )


def test_random_udp_port_draws_distinct_ports_concurrently() -> None:
    port = RandomUdpPort("127.0.0.1", 35017, 35063)
    ports = Crowd(port.value, 23).results()
    assert len(set(ports)) == len(ports), (
        f"RandomUdpPort handed out repeated ports {sorted(ports)}"
    )


def test_safe_port_draws_port_above_unsafe_ones() -> None:
    begin = 10081
    end = 32767
    port = SafePort().value()
    assert begin <= port <= end, (
        f"SafePort drew port {port} that browsers refuse or kernels reserve"
    )


def test_safe_port_draws_distinct_ports_concurrently() -> None:
    port = SafePort()
    ports = Crowd(port.value, 29).results()
    assert len(set(ports)) == len(ports), (
        f"SafePort handed out repeated ports {sorted(ports)}"
    )
