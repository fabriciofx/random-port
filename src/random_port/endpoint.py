# SPDX-FileCopyrightText: Copyright (C) 2025-2026 Fabrício Barros Cabral
# SPDX-License-Identifier: MIT
import socket
import threading
from abc import ABC, abstractmethod
from typing import final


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
