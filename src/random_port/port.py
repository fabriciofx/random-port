# SPDX-FileCopyrightText: Copyright (C) 2025-2026 Fabrício Barros Cabral
# SPDX-License-Identifier: MIT
import random
import threading
from abc import ABC, abstractmethod
from typing import final

from random_port.endpoint import SocketEndpoint, SyncEndpoint
from random_port.registry import MemoryRegistry
from random_port.transport import Tcp, Transport, Udp

_lock = threading.Lock()
_registry = MemoryRegistry(set(), threading.Lock())


@final
class PortInUseError(OSError):
    """Error for a busy port.

    +-------------------------------------------------------------+
    | Signals that a fixed TCP or UDP port, or every port within  |
    | a range, cannot be used because other sockets are already   |
    | bound to them on the same host.                             |
    +-------------------------------------------------------------+
    """


class Port(ABC):
    """Network port.

    +------------------------------------------------------+
    | A port number that a TCP or UDP server can bind on a |
    | host, whatever the strategy used to pick it.         |
    +------------------------------------------------------+
    """

    @abstractmethod
    def value(self) -> int:
        pass


@final
class RandomPort(Port):
    """Random free port of any transport.

    +--------------------------------------------------------+
    | A port of the given transport drawn at random within a |
    | range, guaranteed to be free to bind on the host when  |
    | it is drawn and never handed out twice in the process. |
    +--------------------------------------------------------+
    """

    def __init__(
        self, transport: Transport, host: str, start: int, end: int
    ) -> None:
        self.__transport = transport
        self.__host = host
        self.__begin = start
        self.__end = end

    def value(self) -> int:
        span = range(self.__begin, self.__end + 1)
        for port in random.sample(span, len(span)):
            if SyncEndpoint(
                SocketEndpoint(self.__host, port, self.__transport.kind()),
                _lock,
            ).free() and _registry.claim(port, self.__transport.kind()):
                return port
        message = (
            f"No {self.__transport.name()} port is free between "
            f"{self.__begin} and {self.__end} on host {self.__host}"
        )
        raise PortInUseError(message)


@final
class FixedPort(Port):
    """Fixed free port of any transport.

    +----------------------------------------------------+
    | A port of the given transport chosen by number,    |
    | guaranteed to be free to bind on the host when its |
    | value is read.                                     |
    +----------------------------------------------------+
    """

    def __init__(self, transport: Transport, num: int, host: str) -> None:
        self.__transport = transport
        self.__num = num
        self.__host = host

    def value(self) -> int:
        if not SyncEndpoint(
            SocketEndpoint(self.__host, self.__num, self.__transport.kind()),
            _lock,
        ).free():
            message = (
                f"{self.__transport.name()} port {self.__num} is already "
                f"in use on host {self.__host}"
            )
            raise PortInUseError(message)
        return self.__num


@final
class RandomTcpPort(Port):
    """Random free TCP port.

    +-------------------------------------------------------+
    | A TCP port drawn at random within a range, guaranteed |
    | to be free to bind on the host when it is drawn and   |
    | never handed out twice in the process.                |
    +-------------------------------------------------------+
    """

    def __init__(
        self, host: str = "127.0.0.1", start: int = 1024, end: int = 65535
    ) -> None:
        self.__host = host
        self.__begin = start
        self.__end = end

    def value(self) -> int:
        return RandomPort(Tcp(), self.__host, self.__begin, self.__end).value()


@final
class RandomUdpPort(Port):
    """Random free UDP port.

    +-------------------------------------------------------+
    | A UDP port drawn at random within a range, guaranteed |
    | to be free to bind on the host when it is drawn and   |
    | never handed out twice in the process.                |
    +-------------------------------------------------------+
    """

    def __init__(
        self, host: str = "127.0.0.1", start: int = 1024, end: int = 65535
    ) -> None:
        self.__host = host
        self.__begin = start
        self.__end = end

    def value(self) -> int:
        return RandomPort(Udp(), self.__host, self.__begin, self.__end).value()


@final
class SafePort(Port):
    """Random free TCP port that browsers agree to open.

    +------------------------------------------------------------+
    | A port drawn between 10081 and 32767, above every port     |
    | Chromium and Firefox refuse as unsafe, such as 1719, 4190  |
    | and 10080, and below the ephemeral ports Linux and macOS   |
    | give to outgoing connections.                              |
    +------------------------------------------------------------+
    """

    def value(self) -> int:
        return RandomTcpPort(start=10081, end=32767).value()


@final
class TcpPort(Port):
    """Fixed free TCP port.

    +-------------------------------------------------------+
    | A TCP port chosen by number, guaranteed to be free to |
    | bind on the host when its value is read.              |
    +-------------------------------------------------------+
    """

    def __init__(self, num: int, host: str = "127.0.0.1") -> None:
        self.__num = num
        self.__host = host

    def value(self) -> int:
        return FixedPort(Tcp(), self.__num, self.__host).value()


@final
class UdpPort(Port):
    """Fixed free UDP port.

    +-------------------------------------------------------+
    | A UDP port chosen by number, guaranteed to be free to |
    | bind on the host when its value is read.              |
    +-------------------------------------------------------+
    """

    def __init__(self, num: int, host: str = "127.0.0.1") -> None:
        self.__num = num
        self.__host = host

    def value(self) -> int:
        return FixedPort(Udp(), self.__num, self.__host).value()
