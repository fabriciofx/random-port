# SPDX-FileCopyrightText: Copyright (C) 2025-2026 Fabrício Barros Cabral
# SPDX-License-Identifier: MIT
import random
import socket
from abc import ABC, abstractmethod
from typing import final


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
        span = range(self.__begin, self.__end + 1)
        for port in random.sample(span, len(span)):
            if SocketEndpoint(self.__host, port, socket.SOCK_STREAM).free():
                return port
        message = (
            f"No TCP port is free between {self.__begin} and "
            f"{self.__end} on host {self.__host}"
        )
        raise PortInUseError(message)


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
        span = range(self.__begin, self.__end + 1)
        for port in random.sample(span, len(span)):
            if SocketEndpoint(self.__host, port, socket.SOCK_DGRAM).free():
                return port
        message = (
            f"No UDP port is free between {self.__begin} and "
            f"{self.__end} on host {self.__host}"
        )
        raise PortInUseError(message)


@final
class TcpPort(Port):
    """Fixed free TCP port.

    +-------------------------------------------------------+
    | A TCP port chosen by number, guaranteed to be free to |
    | bind on the host when its value is read.              |
    +-------------------------------------------------------+
    """

    def __init__(self, num: int, host: str = "127.0.0.1") -> None:
        self.__host = host
        self.__num = num

    def value(self) -> int:
        if not SocketEndpoint(
            self.__host, self.__num, socket.SOCK_STREAM
        ).free():
            message = (
                f"TCP port {self.__num} is already in use on host {self.__host}"
            )
            raise PortInUseError(message)
        return self.__num


@final
class UdpPort(Port):
    """Fixed free UDP port.

    +-------------------------------------------------------+
    | A UDP port chosen by number, guaranteed to be free to |
    | bind on the host when its value is read.              |
    +-------------------------------------------------------+
    """

    def __init__(self, num: int, host: str = "127.0.0.1") -> None:
        self.__host = host
        self.__num = num

    def value(self) -> int:
        if not SocketEndpoint(
            self.__host, self.__num, socket.SOCK_DGRAM
        ).free():
            message = (
                f"UDP port {self.__num} is already in use on host {self.__host}"
            )
            raise PortInUseError(message)
        return self.__num
