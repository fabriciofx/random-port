# Random Port

## Introduction

Usually we need start a TCP or UDP server (mainly to use in tests) but, which
port must be used? So, random-port is the answer. It generate a free random
or fixed TCP/UDP port to be used for any server.

## Requirements

- Python 3.11 or newer.

## How to install

Install it using `pip` command:

```bash
pip install random-port
```

in your project folder.

## Usage

- To use a TCP random port:

```python
from random_port import RandomTcpPort

port = RandomTcpPort().value()
```

- To use a random UDP port:

```python
from random_port import RandomUdpPort

port = RandomUdpPort().value()
```

- To use a fixed TCP port:

```python
from random_port import TcpPort

port = TcpPort(12345).value()
```

- To use a fixed UDP port:

```python
from random_port import UdpPort

port = UdpPort(12345).value()
```

## API

The library is split into four modules:

- `random_port.port`: `Port`, `PortInUseError`, `RandomTcpPort`,
  `RandomUdpPort`, `SafePort`, `TcpPort`, `UdpPort`, `RandomPort`,
  `FixedPort`.
- `random_port.transport`: `Transport`, `Tcp`, `Udp`.
- `random_port.endpoint`: `Endpoint`, `SocketEndpoint`, `SyncEndpoint`.
- `random_port.registry`: `Registry`, `MemoryRegistry`.

`Port`, `PortInUseError`, `RandomTcpPort`, `RandomUdpPort`, `SafePort`,
`TcpPort`, `UdpPort`, `RandomPort`, `FixedPort`, `Tcp` and `Udp` can also be
imported straight from `random_port`, as the examples below do.

Most applications only need `RandomTcpPort`, `RandomUdpPort`, `TcpPort` and
`UdpPort`. The other classes are the building blocks they are composed of,
and are public so they can be composed in other ways.

### Module `random_port.port`

#### `Port`

Abstract interface that represents a network port. Every port class in this
module implements it, so they can be used interchangeably wherever a `Port`
is expected.

Methods:

- `value()` returns `int`: The number of a free port.

Use it as a type to depend on the abstraction instead of a concrete class:

```python
from random_port import Port, RandomTcpPort


def start(port: Port) -> None:
    print(f"Listening on {port.value()}")


start(RandomTcpPort())
```

#### `PortInUseError`

Raised by `TcpPort`, `UdpPort` and `FixedPort` when the fixed port is already
bound by another socket on the same host, and by `RandomTcpPort`,
`RandomUdpPort` and `RandomPort` when every port within the range is already
bound or was already handed out. It is a subclass of `OSError`, so existing
`except OSError` handlers keep working.

```python
from random_port import PortInUseError, TcpPort

try:
    port = TcpPort(18342).value()
except PortInUseError:
    port = TcpPort(18343).value()
```

#### `RandomTcpPort`

Picks a random TCP port, within a range, that is free to bind on a host.
Each call to `value()` tries the ports of the range in random order, each one
at most once, and returns the first free one. A port is never handed out twice
within the same process, even to concurrent threads. When every port of the
range is in use or was already handed out, it raises `PortInUseError`.

```python
RandomTcpPort(host: str = "127.0.0.1", begin: int = 1024, end: int = 65535)
```

Parameters:

- `host` (`str`, default `"127.0.0.1"`): IPv4 address where the port
  availability is checked. Values: an IPv4 address of the machine, or
  `"0.0.0.0"` for all.
- `begin` (`int`, default `1024`): Lowest port number that can be drawn
  (inclusive). Values: `1` to `65535`, not greater than `end`.
- `end` (`int`, default `65535`): Highest port number that can be drawn
  (inclusive). Values: `1` to `65535`, not lower than `begin`.

Examples:

```python
from random_port import RandomTcpPort

port = RandomTcpPort().value()
```

```python
from random_port import RandomTcpPort

port = RandomTcpPort(begin=8000, end=8999).value()
```

```python
from random_port import RandomTcpPort

port = RandomTcpPort("0.0.0.0", 20000, 30000).value()
```

#### `RandomUdpPort`

Picks a random UDP port, within a range, that is free to bind on a host.
Each call to `value()` tries the ports of the range in random order, each one
at most once, and returns the first free one. A port is never handed out twice
within the same process, even to concurrent threads. When every port of the
range is in use or was already handed out, it raises `PortInUseError`.

```python
RandomUdpPort(host: str = "127.0.0.1", begin: int = 1024, end: int = 65535)
```

Parameters:

- `host` (`str`, default `"127.0.0.1"`): IPv4 address where the port
  availability is checked. Values: an IPv4 address of the machine, or
  `"0.0.0.0"` for all.
- `begin` (`int`, default `1024`): Lowest port number that can be drawn
  (inclusive). Values: `1` to `65535`, not greater than `end`.
- `end` (`int`, default `65535`): Highest port number that can be drawn
  (inclusive). Values: `1` to `65535`, not lower than `begin`.

Examples:

```python
from random_port import RandomUdpPort

port = RandomUdpPort().value()
```

```python
from random_port import RandomUdpPort

port = RandomUdpPort(begin=5000, end=5999).value()
```

```python
from random_port import RandomUdpPort

port = RandomUdpPort("0.0.0.0", 40000, 50000).value()
```

#### `SafePort`

Picks a random TCP port, free to bind on `127.0.0.1`, that browsers agree to
open. The port is drawn between `10081` and `32767`: above every port Chromium
and Firefox refuse as unsafe, such as `1719`, `4190` and `10080`, and below
the ephemeral ports Linux and macOS give to outgoing connections. It behaves
like `RandomTcpPort` over that range, so a port is never handed out twice
within the same process, and `PortInUseError` is raised when the whole range
is taken.

```python
SafePort()
```

Example:

```python
from random_port import SafePort

port = SafePort().value()
```

#### `TcpPort`

Represents a fixed TCP port on a host. `value()` returns the port when it is
free to bind; otherwise it raises `PortInUseError` immediately.

```python
TcpPort(num: int, host: str = "127.0.0.1")
```

Parameters:

- `num` (`int`, required): The TCP port number to use. Values: `1` to `65535`.
- `host` (`str`, default `"127.0.0.1"`): IPv4 address where the port
  availability is checked. Values: an IPv4 address of the machine, or
  `"0.0.0.0"` for all.

Examples:

```python
from random_port import TcpPort

port = TcpPort(18342).value()
```

```python
from random_port import TcpPort

port = TcpPort(27519, "0.0.0.0").value()
```

#### `UdpPort`

Represents a fixed UDP port on a host. `value()` returns the port when it is
free to bind; otherwise it raises `PortInUseError` immediately.

```python
UdpPort(num: int, host: str = "127.0.0.1")
```

Parameters:

- `num` (`int`, required): The UDP port number to use. Values: `1` to `65535`.
- `host` (`str`, default `"127.0.0.1"`): IPv4 address where the port
  availability is checked. Values: an IPv4 address of the machine, or
  `"0.0.0.0"` for all.

Examples:

```python
from random_port import UdpPort

port = UdpPort(41723).value()
```

```python
from random_port import UdpPort

port = UdpPort(36087, "0.0.0.0").value()
```

#### `RandomPort`

Picks a random port of any transport, within a range, that is free to bind on
a host. It is what `RandomTcpPort` and `RandomUdpPort` delegate to, so it
behaves exactly like them: the ports of the range are tried in random order,
each one at most once, and a port is never handed out twice within the same
process. It shares the same process wide registry with `RandomTcpPort` and
`RandomUdpPort`. When no port is left, it raises `PortInUseError`. Unlike the
classes above, every parameter is required.

```python
RandomPort(transport: Transport, host: str, begin: int, end: int)
```

Parameters:

- `transport` (`Transport`, required): Transport protocol of the port. Values:
  `Tcp()` or `Udp()`.
- `host` (`str`, required): IPv4 address where the port availability is checked.
  Values: an IPv4 address of the machine, or `"0.0.0.0"` for all.
- `begin` (`int`, required): Lowest port number that can be drawn (inclusive).
  Values: `1` to `65535`, not greater than `end`.
- `end` (`int`, required): Highest port number that can be drawn (inclusive).
  Values: `1` to `65535`, not lower than `begin`.

Examples:

```python
from random_port import RandomPort, Tcp

port = RandomPort(Tcp(), "127.0.0.1", 21000, 21999).value()
```

```python
from random_port import RandomPort, Tcp, Udp
from random_port.transport import Transport


def draw(transport: Transport) -> int:
    return RandomPort(transport, "127.0.0.1", 1024, 65535).value()


ports = [draw(Tcp()), draw(Udp())]
```

#### `FixedPort`

Represents a fixed port of any transport on a host. It is what `TcpPort` and
`UdpPort` delegate to: `value()` returns the port when it is free to bind;
otherwise it raises `PortInUseError` immediately. Unlike `TcpPort` and
`UdpPort`, every parameter is required.

```python
FixedPort(transport: Transport, num: int, host: str)
```

Parameters:

- `transport` (`Transport`, required): Transport protocol of the port. Values:
  `Tcp()` or `Udp()`.
- `num` (`int`, required): The port number to use. Values: `1` to `65535`.
- `host` (`str`, required): IPv4 address where the port availability is checked.
  Values: an IPv4 address of the machine, or `"0.0.0.0"` for all.

Examples:

```python
from random_port import FixedPort, Udp

port = FixedPort(Udp(), 43127, "127.0.0.1").value()
```

```python
from random_port import FixedPort, Tcp

port = FixedPort(Tcp(), 29384, "0.0.0.0").value()
```

### Module `random_port.transport`

#### `Transport`

Abstract interface that represents a transport protocol. It tells which kind
of socket binds a port of that protocol and how the protocol is named in
error messages. `RandomPort` and `FixedPort` receive a `Transport` to know
which protocol to check.

Methods:

- `kind()` returns `socket.SocketKind`: Kind of socket that binds a port of this
  protocol.
- `name()` returns `str`: Name of the protocol, as shown in `PortInUseError`
  messages.

```python
from random_port import Tcp
from random_port.transport import Transport


def describe(transport: Transport) -> str:
    return f"{transport.name()} uses {transport.kind().name}"


print(describe(Tcp()))
```

#### `Tcp`

The TCP protocol. `kind()` returns `socket.SOCK_STREAM` and `name()` returns
`"TCP"`. It takes no parameters.

```python
Tcp()
```

Example:

```python
from random_port import RandomPort, Tcp

port = RandomPort(Tcp(), "127.0.0.1", 30000, 39999).value()
```

#### `Udp`

The UDP protocol. `kind()` returns `socket.SOCK_DGRAM` and `name()` returns
`"UDP"`. It takes no parameters.

```python
Udp()
```

Example:

```python
from random_port import FixedPort, Udp

port = FixedPort(Udp(), 38251, "127.0.0.1").value()
```

### Module `random_port.endpoint`

#### `Endpoint`

Abstract interface that represents a host and port pair, which a server may
or may not be able to bind, depending on the sockets already bound there.

Methods:

- `free()` returns `bool`: `True` when the port can be bound on the host.

```python
import socket

from random_port.endpoint import Endpoint, SocketEndpoint


def report(endpoint: Endpoint) -> str:
    return "free" if endpoint.free() else "busy"


print(report(SocketEndpoint("127.0.0.1", 24519, socket.SOCK_STREAM)))
```

#### `SocketEndpoint`

Checks whether a port is free by trying to bind an IPv4 socket of the given
kind to the host and port, and closing it right away. It is not safe for
concurrent threads checking the same port: one thread's check may see the
other's socket and report the port as busy. Wrap it in a `SyncEndpoint` for
concurrent use.

```python
SocketEndpoint(host: str, num: int, kind: socket.SocketKind)
```

Parameters:

- `host` (`str`, required): IPv4 address to check the port on. Values: an IPv4
  address of the machine, or `"0.0.0.0"` for all.
- `num` (`int`, required): Port number to check. Values: `1` to `65535`.
- `kind` (`socket.SocketKind`, required): Kind of socket used to check. Values:
  `socket.SOCK_STREAM` for TCP, `socket.SOCK_DGRAM` for UDP.

Examples:

```python
import socket

from random_port.endpoint import SocketEndpoint

free = SocketEndpoint("127.0.0.1", 25813, socket.SOCK_STREAM).free()
```

```python
import socket

from random_port import Udp
from random_port.endpoint import SocketEndpoint

free = SocketEndpoint("0.0.0.0", 47092, Udp().kind()).free()
```

#### `SyncEndpoint`

Decorates another `Endpoint` with a lock, so only one thread at a time runs
its check. Threads that share the same lock never mistake each other's check
for a busy port. `RandomPort` and `FixedPort` use it with a process wide lock.

```python
SyncEndpoint(origin: Endpoint, lock: threading.Lock)
```

Parameters:

- `origin` (`Endpoint`, required): The endpoint whose check is guarded. Values:
  any `Endpoint`, usually a `SocketEndpoint`.
- `lock` (`threading.Lock`, required): Lock held while the origin's check runs.
  Values: a `threading.Lock()` shared by the threads.

Example:

```python
import socket
import threading
from concurrent.futures import ThreadPoolExecutor

from random_port.endpoint import SocketEndpoint, SyncEndpoint

endpoint = SyncEndpoint(
    SocketEndpoint("127.0.0.1", 26742, socket.SOCK_STREAM),
    threading.Lock(),
)
with ThreadPoolExecutor(max_workers=8) as pool:
    frees = list(pool.map(lambda _: endpoint.free(), range(8)))
```

### Module `random_port.registry`

#### `Registry`

Abstract interface that records the ports already handed out, so the same
port is never given to two callers.

Methods:

- `claim(num, kind)` returns `bool`: `True` when the port was not claimed yet,
  and records it as claimed; `False` otherwise.

```python
import socket
import threading

from random_port.registry import MemoryRegistry, Registry


def reserve(registry: Registry, num: int) -> bool:
    return registry.claim(num, socket.SOCK_STREAM)


registry = MemoryRegistry(set(), threading.Lock())
print(reserve(registry, 31578))
```

#### `MemoryRegistry`

Keeps the claimed ports in a set in process memory, guarded by a lock, so
concurrent threads never claim the same port. Claims are kept per socket kind,
so TCP port `5000` and UDP port `5000` are claimed separately. Claimed ports
are never released. `RandomPort` uses a process wide `MemoryRegistry` of its
own; a new `MemoryRegistry` starts empty and does not share claims with it.

```python
MemoryRegistry(ports: set[tuple[socket.SocketKind, int]], lock: threading.Lock)
```

Parameters:

- `ports` (`set[tuple[socket.SocketKind, int]]`, required): Ports already
  claimed, as `(kind, num)` pairs. Values: usually `set()`; or pairs such as
  `{(socket.SOCK_STREAM, 8080)}` already claimed.
- `lock` (`threading.Lock`, required): Lock held while a claim is checked and
  recorded. Values: a `threading.Lock()` shared by the threads.

Examples:

```python
import socket
import threading

from random_port.registry import MemoryRegistry

registry = MemoryRegistry(set(), threading.Lock())
first = registry.claim(32691, socket.SOCK_STREAM)
second = registry.claim(32691, socket.SOCK_STREAM)
```

```python
import socket
import threading

from random_port.registry import MemoryRegistry

registry = MemoryRegistry({(socket.SOCK_DGRAM, 8080)}, threading.Lock())
claimed = registry.claim(8080, socket.SOCK_DGRAM)
```

## License

The MIT License (MIT)

Copyright (C) 2025-2026 Fabrício Barros Cabral

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included
in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NON-INFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
