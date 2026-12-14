# SPDX-FileCopyrightText: Copyright (C) 2025-2026 Fabrício Barros Cabral
# SPDX-License-Identifier: MIT
import socket
from abc import ABC, abstractmethod
from typing import final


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
