# SPDX-FileCopyrightText: Copyright (C) 2025-2026 Fabrício Barros Cabral
# SPDX-License-Identifier: MIT
import socket

import pytest

from random_port.pool import (
    FixedPort,
    PortInUseError,
    RandomPort,
    SocketEndpoint,
    Tcp,
    TcpPort,
    TcpRandomPort,
    Udp,
    UdpPort,
    UdpRandomPort,
)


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
    begin = 12344
    end = 12345
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setblocking(False)
    server.bind((host, begin))
    port = TcpRandomPort(host, begin, end).value()
    server.close()
    assert port == end


def test_udp_in_use() -> None:
    host = "127.0.0.1"
    begin = 12344
    end = 12345
    server = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    server.setblocking(False)
    server.bind((host, begin))
    port = UdpRandomPort(host, begin, end).value()
    server.close()
    assert port == end


def test_tcp_port() -> None:
    num = 12345
    port = TcpPort(num).value()
    assert port == num


def test_udp_port() -> None:
    num = 12345
    port = UdpPort(num).value()
    assert port == num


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
