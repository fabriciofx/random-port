# SPDX-FileCopyrightText: Copyright (C) 2025-2026 Fabrício Barros Cabral
# SPDX-License-Identifier: MIT
import socket
import threading
from abc import ABC, abstractmethod
from typing import final


class Registry(ABC):
    """Port registry.

    +--------------------------------------------------------+
    | A record of the ports already handed out, so that the  |
    | same port is never given to two callers.               |
    +--------------------------------------------------------+
    """

    @abstractmethod
    def claim(self, num: int, kind: socket.SocketKind) -> bool:
        pass


@final
class MemoryRegistry(Registry):
    """Registry kept in process memory.

    +--------------------------------------------------------+
    | A registry that remembers claimed ports, per socket    |
    | kind, in a set guarded by a lock, so concurrent        |
    | threads of the same process never claim the same port. |
    +--------------------------------------------------------+
    """

    def __init__(
        self, ports: set[tuple[socket.SocketKind, int]], lock: threading.Lock
    ) -> None:
        self.__ports = ports
        self.__lock = lock

    def claim(self, num: int, kind: socket.SocketKind) -> bool:
        with self.__lock:
            if (kind, num) in self.__ports:
                return False
            self.__ports.add((kind, num))
            return True
