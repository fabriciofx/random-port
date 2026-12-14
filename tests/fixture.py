# SPDX-FileCopyrightText: Copyright (C) 2025-2026 Fabrício Barros Cabral
# SPDX-License-Identifier: MIT
import socket
import threading
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from typing import Generic, TypeVar, final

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
