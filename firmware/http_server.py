"""Small HTTP/1.x server for MicroPython. One request per TCP connection."""
import errno
import select
import socket
from time import ticks_ms, ticks_diff
import routes

MAX_CLIENTS = 6
MAX_HEADER = 2048      # Includes the blank line.
MAX_BODY = 256
CHUNK = 512
READ_MS = 2000
WRITE_MS = 3000
REASONS = {200: "OK", 400: "Bad Request", 403: "Forbidden",
           404: "Not Found", 500: "Internal Server Error"}
AGAIN = (errno.EAGAIN, getattr(errno, "EWOULDBLOCK", errno.EAGAIN), 10035)


def close_quietly(stream):
    if stream is not None:
        try:
            stream.close()
        except OSError:
            pass


class Request:
    def __init__(self):
        self.method = "-"
        self.path = "-"
        self.buffer = bytearray()
        self.length = None

    def request_line(self, line):
        if line.endswith(b"\r"):
            line = line[:-1]
        parts = line.split(b" ", 3)
        if len(parts) != 3 or not parts[0] or not parts[1].startswith(b"/"):
            raise ValueError()
        if len(parts[0]) > 32 or len(parts[1]) > 512:
            raise ValueError()
        for field in parts[:2]:
            for c in field:
                if c < 33 or c > 126:
                    raise ValueError()
        self.method = parts[0].decode()
        self.path = parts[1].split(b"?", 1)[0].decode()
        if parts[2] not in (b"HTTP/1.0", b"HTTP/1.1"):
            raise ValueError()

    def headers(self, raw):
        lines = raw.split(b"\n", 41)
        if len(lines) > 41:
            raise ValueError()
        length = None
        for line in lines[1:]:
            name_value = line.split(b":", 1)
            if len(name_value) != 2 or not name_value[0]:
                raise ValueError()
            name, value = name_value
            for c in name:
                if not (65 <= c <= 90 or 97 <= c <= 122 or 48 <= c <= 57
                        or c in b"!#$%&'*+-.^_\x60|~"):
                    raise ValueError()
            name = name.lower()
            if name == b"transfer-encoding":
                raise ValueError()  # No chunked bodies or ambiguous framing.
            if name == b"content-length":
                value = value.strip(b" \t\r")
                if length is not None or not value or len(value) > 6:
                    raise ValueError()
                for c in value:
                    if not 48 <= c <= 57:
                        raise ValueError()
                length = int(value)
                if length > MAX_BODY:
                    raise ValueError()
        self.length = length or 0

    def feed(self, chunk):
        """Return True once the full declared body is present."""
        self.buffer.extend(chunk)
        if self.length is None:
            if self.method == "-":
                end = self.buffer.find(b"\n")
                if end >= 0:
                    self.request_line(bytes(self.buffer[:end]))
            end = self.buffer.find(b"\r\n\r\n")
            if end < 0:
                if len(self.buffer) >= MAX_HEADER:
                    raise ValueError()
                return False
            if end + 4 > MAX_HEADER:
                raise ValueError()
            raw = bytes(self.buffer[:end])
            # Reject bare CR or LF in header lines.
            flat = raw.replace(b"\r\n", b"")
            if b"\r" in flat or b"\n" in flat:
                raise ValueError()
            self.headers(raw)
            self.buffer = self.buffer[end + 4:]
        return len(self.buffer) >= self.length


class Client:
    def __init__(self, sock, ip):
        self.sock = sock
        self.ip = ip
        self.request = Request()
        self.started = ticks_ms()
        self.file = None
        self.pending = None
        self.log_line = None

    def respond(self, bad=False):
        req = self.request
        if bad and req.path == "-":
            # Keep a visible path for an interrupted "GET /", when possible.
            first = bytes(req.buffer[:550]).split(b"\n", 1)[0].strip()
            try:
                req.request_line(first + b" HTTP/1.0")
            except ValueError:
                pass
        body = b"" if bad else bytes(req.buffer[:req.length])
        decision, mac, response = routes.handle(self.ip, req.method, req.path, body, bad)
        status, mime, size, data, self.file = response
        self.log_line = "%s ip=%s mac=%s path=%s status=%d" % (
            decision, self.ip, mac or "unknown", req.path, status)
        header = ("HTTP/1.1 %d %s\r\nContent-Type: %s\r\nContent-Length: %d\r\n"
                  "Connection: close\r\nCache-Control: no-store\r\n\r\n"
                  % (status, REASONS[status], mime, size))
        self.pending = memoryview(header.encode() + (data or b""))
        self.started = ticks_ms()
        self.request = None  # Release the receive buffer and switch to writing.

    def read(self):
        chunk = self.sock.recv(CHUNK)
        if chunk is None:
            return False
        if not chunk:
            if not self.request.buffer and self.request.length is None:
                return True  # Browser opened a connection but sent nothing.
            self.respond(True)
        else:
            try:
                complete = self.request.feed(chunk)
            except ValueError:
                # Unread data can reset TCP on close and hide the error reply.
                # Drain only a bounded amount already queued on this socket.
                for _ in range(4):
                    try:
                        if not self.sock.recv(CHUNK):
                            break
                    except OSError:
                        break
                self.respond(True)
            else:
                if complete:
                    self.respond()
        return False

    def write(self):
        """One bounded write. Keep any unsent suffix for the next POLLOUT."""
        if not len(self.pending):
            block = self.file.read(CHUNK)
            if not block:
                return True
            self.pending = memoryview(block)
        if hasattr(self.sock, "write"):
            sent = self.sock.write(self.pending)
        else:
            sent = self.sock.send(self.pending)  # Desktop sockets
        if sent is None:
            return False
        if sent <= 0:
            raise OSError()
        self.pending = self.pending[sent:]
        return not len(self.pending) and self.file is None

    def close(self, reason=""):
        if self.log_line is None and self.request is not None:
            req = self.request
            if req.buffer or req.length is not None:
                # A reset can arrive before an HTTP response is possible.
                self.respond(True)
                reason = reason or "disconnected"
        close_quietly(self.file)
        close_quietly(self.sock)
        if self.log_line:
            print(self.log_line + (" " + reason if reason else ""))


class Server:
    def __init__(self, host="192.168.4.1", port=80):
        self.clients = {}
        self.poll = select.poll()
        self.listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            self.listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            address = socket.getaddrinfo(host, port, socket.AF_INET, socket.SOCK_STREAM)[0][-1]
            self.listener.bind(address)
            self.listener.listen(MAX_CLIENTS)
            self.listener.setblocking(False)
            self.poll.register(self.listener, select.POLLIN)
        except Exception:
            self.listener.close()
            raise

    def accept(self):
        sock, peer = self.listener.accept()
        try:
            sock.setblocking(False)
            client = Client(sock, peer[0])
            self.poll.register(sock, select.POLLIN)
            self.clients[sock] = client
        except Exception:
            close_quietly(sock)
            raise
        if len(self.clients) == MAX_CLIENTS:
            self.poll.unregister(self.listener)  # Let the backlog wait.

    def drop(self, sock, reason=""):
        client = self.clients.pop(sock)
        self.poll.unregister(sock)
        if len(self.clients) == MAX_CLIENTS - 1:
            self.poll.register(self.listener, select.POLLIN)
        client.close(reason)

    def step(self, wait_ms):
        for event in self.poll.poll(wait_ms):
            sock, flags = event[0], event[1]
            if sock is self.listener:
                try:
                    self.accept()
                except OSError:
                    pass  # The peer may have gone away before accept().
                continue
            client = self.clients[sock]
            try:
                if client.request is not None and flags & select.POLLIN:
                    if client.read():
                        self.drop(sock)
                    elif client.request is None:
                        self.poll.modify(sock, select.POLLOUT)
                elif client.request is None and flags & select.POLLOUT:
                    if client.write():
                        self.drop(sock)
                else:
                    self.drop(sock, "disconnected")
            except OSError as exc:
                if sock in self.clients and (not exc.args or exc.args[0] not in AGAIN):
                    self.drop(sock, "io-error")

        now = ticks_ms()
        for sock in list(self.clients):
            client = self.clients[sock]
            age = ticks_diff(now, client.started)
            if client.request is not None and age >= READ_MS:
                if client.request.buffer or client.request.length is not None:
                    client.respond(True)
                    self.poll.modify(sock, select.POLLOUT)
                else:
                    self.drop(sock)
            elif client.request is None and age >= WRITE_MS:
                self.drop(sock, "write-timeout")

    def close(self):
        for sock in list(self.clients):
            self.drop(sock, "shutdown")
        close_quietly(self.listener)

