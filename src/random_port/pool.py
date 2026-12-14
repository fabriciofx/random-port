# SPDX-FileCopyrightText: Copyright (C) 2025-2026 Fabrício Barros Cabral
# SPDX-License-Identifier: MIT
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
