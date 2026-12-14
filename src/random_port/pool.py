# SPDX-FileCopyrightText: Copyright (C) 2025-2026 Fabrício Barros Cabral
# SPDX-License-Identifier: MIT
import random
import socket
import threading
from abc import ABC, abstractmethod
from typing import final

_lock = threading.Lock()


@final
class PortInUseError(OSError):
    """Error for a busy port.

    +-------------------------------------------------------------+
    | Signals that a fixed TCP or UDP port, or every port within  |
    | a range, cannot be used because other sockets are already   |
    | bound to them on the same host.                             |
    +-------------------------------------------------------------+
    """


class Endpoint(ABC):
    """Network endpoint.

    +-------------------------------------------------------+
    | A host and port pair that a server may or may not be  |
    | able to bind, depending on the sockets already there. |
    +-------------------------------------------------------+
    """

    @abstractmethod
    def free(self) -> bool:
        pass


@final
class SocketEndpoint(Endpoint):
    """Endpoint probed by a real socket.

    +---------------------------------------------------------+
    | An endpoint whose availability is known by trying to    |
    | bind an IPv4 socket of the given kind (stream for TCP,  |
    | datagram for UDP) to its host and port.                 |
    +---------------------------------------------------------+
    """

    def __init__(self, host: str, num: int, kind: socket.SocketKind) -> None:
        self.__host = host
        self.__num = num
        self.__kind = kind

    def free(self) -> bool:
        with socket.socket(socket.AF_INET, self.__kind) as sckt:
            try:
                sckt.bind((self.__host, self.__num))
            except OSError:
                return False
            return True


@final
class SyncEndpoint(Endpoint):
    """Endpoint probed one thread at a time.

    +---------------------------------------------------------+
    | A decorator that guards another endpoint with a lock,   |
    | so concurrent threads sharing the lock never mistake    |
    | each other's probe for a busy port.                     |
    +---------------------------------------------------------+
    """

    def __init__(self, origin: Endpoint, lock: threading.Lock) -> None:
        self.__origin = origin
        self.__lock = lock

    def free(self) -> bool:
        with self.__lock:
            return self.__origin.free()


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


class Transport(ABC):
    """Transport protocol.

    +------------------------------------------------------+
    | A transport protocol a port belongs to, known by the |
    | socket kind that binds it and by its own name.       |
    +------------------------------------------------------+
    """

    @abstractmethod
    def kind(self) -> socket.SocketKind:
        pass

    @abstractmethod
    def name(self) -> str:
        pass


@final
class Tcp(Transport):
    """TCP protocol.

    +----------------------------------------------------+
    | The connection oriented transport, bound through a |
    | stream socket.                                     |
    +----------------------------------------------------+
    """

    def kind(self) -> socket.SocketKind:
        return socket.SOCK_STREAM

    def name(self) -> str:
        return "TCP"


@final
class Udp(Transport):
    """UDP protocol.

    +-----------------------------------------------+
    | The connectionless transport, bound through a |
    | datagram socket.                              |
    +-----------------------------------------------+
    """

    def kind(self) -> socket.SocketKind:
        return socket.SOCK_DGRAM

    def name(self) -> str:
        return "UDP"


@final
class RandomPort(Port):
    """Random free port of any transport.

    +--------------------------------------------------------+
    | A port of the given transport drawn at random within a |
    | range, guaranteed to be free to bind on the host when  |
    | it is drawn.                                           |
    +--------------------------------------------------------+
    """

    def __init__(
        self, transport: Transport, host: str, begin: int, end: int
    ) -> None:
        self.__transport = transport
        self.__host = host
        self.__begin = begin
        self.__end = end

    def value(self) -> int:
        span = range(self.__begin, self.__end + 1)
        for port in random.sample(span, len(span)):
            if SyncEndpoint(
                SocketEndpoint(self.__host, port, self.__transport.kind()),
                _lock,
            ).free():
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
class TcpRandomPort(Port):
    """Random free TCP port.

    +-------------------------------------------------------+
    | A TCP port drawn at random within a range, guaranteed |
    | to be free to bind on the host when it is drawn.      |
    +-------------------------------------------------------+
    """

    def __init__(
        self, host: str = "127.0.0.1", begin: int = 1024, end: int = 65535
    ) -> None:
        self.__host = host
        self.__begin = begin
        self.__end = end

    def value(self) -> int:
        return RandomPort(Tcp(), self.__host, self.__begin, self.__end).value()


@final
class UdpRandomPort(Port):
    """Random free UDP port.

    +-------------------------------------------------------+
    | A UDP port drawn at random within a range, guaranteed |
    | to be free to bind on the host when it is drawn.      |
    +-------------------------------------------------------+
    """

    def __init__(
        self, host: str = "127.0.0.1", begin: int = 1024, end: int = 65535
    ) -> None:
        self.__host = host
        self.__begin = begin
        self.__end = end

    def value(self) -> int:
        return RandomPort(Udp(), self.__host, self.__begin, self.__end).value()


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
