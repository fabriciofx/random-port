# SPDX-FileCopyrightText: Copyright (C) 2025-2026 Fabrício Barros Cabral
# SPDX-License-Identifier: MIT
import socket

from random_port import (
    FixedPort,
    RandomPort,
    RandomTcpPort,
    SafePort,
    Tcp,
    Udp,
)
from tests.fixture import FreeNumber


def test_package_exports_random_tcp_port() -> None:
    begin = 24137
    end = 24899
    port = RandomTcpPort("127.0.0.1", begin, end).value()
    assert begin <= port <= end, (
        f"Package RandomTcpPort drew port {port} outside range {begin}-{end}"
    )


def test_package_exports_tcp() -> None:
    num = FreeNumber(socket.SOCK_STREAM).value()
    port = FixedPort(Tcp(), num, "127.0.0.1").value()
    assert port == num, f"Package Tcp made FixedPort return {port} not {num}"


def test_package_exports_udp() -> None:
    begin = 37219
    end = 37883
    port = RandomPort(Udp(), "127.0.0.1", begin, end).value()
    assert begin <= port <= end, (
        f"Package Udp made RandomPort draw {port} outside {begin}-{end}"
    )


def test_package_exports_safe_port() -> None:
    begin = 10081
    end = 32767
    port = SafePort().value()
    assert begin <= port <= end, (
        f"Package SafePort drew port {port} outside browser safe range"
    )
