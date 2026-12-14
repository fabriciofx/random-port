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
from random_port.port import TcpRandomPort

port = TcpRandomPort().value()
```

- To use a random UDP port:

```python
from random_port.port import UdpRandomPort

port = UdpRandomPort().value()
```

- To use a fixed TCP port:

```python
from random_port.port import TcpPort

port = TcpPort(12345).value()
```

- To use a fixed UDP port:

```python
from random_port.port import UdpPort

port = UdpPort(12345).value()
```

## API

All classes live in the `random_port.port` module and implement the `Port`
interface, so they can be used interchangeably wherever a `Port` is expected.

### `Port`

Abstract interface that represents a network port.

| Method    | Returns | Description                      |
|-----------|---------|----------------------------------|
| `value()` | `int`   | The number of a free port.       |

Use it as a type to depend on the abstraction instead of a concrete class:

```python
from random_port.port import Port, TcpRandomPort


def start(port: Port) -> None:
    print(f"Listening on {port.value()}")


start(TcpRandomPort())
```

### `PortInUseError`

Raised by `TcpPort` and `UdpPort` when the fixed port is already bound by
another socket on the same host, and by `TcpRandomPort` and `UdpRandomPort`
when every port within the range is already bound. It is a subclass of `OSError`, so existing
`except OSError` handlers keep working.

```python
from random_port.port import PortInUseError, TcpPort

try:
    port = TcpPort(18342).value()
except PortInUseError:
    port = TcpPort(18343).value()
```

### `TcpRandomPort`

Picks a random TCP port, within a range, that is free to bind on a host.
Each call to `value()` tries the ports of the range in random order, each one
at most once, and returns the first free one. A port is never handed out twice
within the same process, even to concurrent threads. When every port of the
range is in use or was already handed out, it raises `PortInUseError`.

```python
TcpRandomPort(host: str = "127.0.0.1", begin: int = 1024, end: int = 65535)
```

| Parameter | Type  | Default       | Description                                                    |
|-----------|-------|---------------|----------------------------------------------------------------|
| `host`    | `str` | `"127.0.0.1"` | IPv4 address where the port availability is checked.           |
| `begin`   | `int` | `1024`        | Lowest port number that can be drawn (inclusive).              |
| `end`     | `int` | `65535`       | Highest port number that can be drawn (inclusive).             |

Examples:

```python
from random_port.port import TcpRandomPort

port = TcpRandomPort().value()
```

```python
from random_port.port import TcpRandomPort

port = TcpRandomPort(begin=8000, end=8999).value()
```

```python
from random_port.port import TcpRandomPort

port = TcpRandomPort("0.0.0.0", 20000, 30000).value()
```

### `UdpRandomPort`

Picks a random UDP port, within a range, that is free to bind on a host.
Each call to `value()` tries the ports of the range in random order, each one
at most once, and returns the first free one. A port is never handed out twice
within the same process, even to concurrent threads. When every port of the
range is in use or was already handed out, it raises `PortInUseError`.

```python
UdpRandomPort(host: str = "127.0.0.1", begin: int = 1024, end: int = 65535)
```

| Parameter | Type  | Default       | Description                                                    |
|-----------|-------|---------------|----------------------------------------------------------------|
| `host`    | `str` | `"127.0.0.1"` | IPv4 address where the port availability is checked.           |
| `begin`   | `int` | `1024`        | Lowest port number that can be drawn (inclusive).              |
| `end`     | `int` | `65535`       | Highest port number that can be drawn (inclusive).             |

Examples:

```python
from random_port.port import UdpRandomPort

port = UdpRandomPort().value()
```

```python
from random_port.port import UdpRandomPort

port = UdpRandomPort(begin=5000, end=5999).value()
```

```python
from random_port.port import UdpRandomPort

port = UdpRandomPort("0.0.0.0", 40000, 50000).value()
```

### `TcpPort`

Represents a fixed TCP port on a host. `value()` returns the port when it is
free to bind; otherwise it raises `PortInUseError` immediately.

```python
TcpPort(num: int, host: str = "127.0.0.1")
```

| Parameter | Type  | Default       | Description                                          |
|-----------|-------|---------------|------------------------------------------------------|
| `num`     | `int` | —             | The TCP port number to use.                          |
| `host`    | `str` | `"127.0.0.1"` | IPv4 address where the port availability is checked. |

Examples:

```python
from random_port.port import TcpPort

port = TcpPort(18342).value()
```

```python
from random_port.port import TcpPort

port = TcpPort(27519, "0.0.0.0").value()
```

### `UdpPort`

Represents a fixed UDP port on a host. `value()` returns the port when it is
free to bind; otherwise it raises `PortInUseError` immediately.

```python
UdpPort(num: int, host: str = "127.0.0.1")
```

| Parameter | Type  | Default       | Description                                          |
|-----------|-------|---------------|------------------------------------------------------|
| `num`     | `int` | —             | The UDP port number to use.                          |
| `host`    | `str` | `"127.0.0.1"` | IPv4 address where the port availability is checked. |

Examples:

```python
from random_port.port import UdpPort

port = UdpPort(41723).value()
```

```python
from random_port.port import UdpPort

port = UdpPort(36087, "0.0.0.0").value()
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
