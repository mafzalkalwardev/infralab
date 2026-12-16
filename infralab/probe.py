"""Standard-library probe run in a disposable, single-network container."""

import errno
import socket
import sys
from http.client import HTTPConnection


def probe(local, remote, port=8000):
    control = HTTPConnection(local, port, timeout=4)
    try:
        control.request("GET", "/health")
        if control.getresponse().status != 200:
            raise RuntimeError("Positive control failed")
    finally:
        control.close()

    # An HTTP error still proves a working TCP route. Only accept a timeout
    # or an explicit unreachable network, never generic client failures.
    try:
        with socket.create_connection((remote, port), timeout=4):
            return "reachable"
    except TimeoutError:
        return "timeout"
    except OSError as exc:
        if exc.errno in (errno.ENETUNREACH, errno.EHOSTUNREACH):
            return "unreachable"
        raise


if __name__ == "__main__":
    print(probe(sys.argv[1], sys.argv[2]))
