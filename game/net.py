"""Jaringan LAN sederhana: TCP untuk data game, UDP broadcast untuk mencari room."""
import json
import socket
import errno

VERSION = "2.0"
TCP_PORT = 50506
BEACON_PORT = 50505
MAGIC = "MERANTAU-LAN"


def local_ips():
    ips = set()
    try:
        for ip in socket.gethostbyname_ex(socket.gethostname())[2]:
            if not ip.startswith("127."):
                ips.add(ip)
    except OSError:
        pass
    try:  # cara cadangan: lihat alamat yang dipakai untuk keluar jaringan (tidak mengirim data)
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("10.255.255.255", 1))
        ip = s.getsockname()[0]
        s.close()
        if not ip.startswith("127."):
            ips.add(ip)
    except OSError:
        pass
    return sorted(ips) or ["127.0.0.1"]


class Conn:
    """Koneksi TCP non-blocking, pesan JSON per baris."""

    def __init__(self, sock):
        sock.setblocking(False)
        try:
            sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        except OSError:
            pass
        self.sock = sock
        self.inbuf = b""
        self.out = b""
        self.closed = False

    def send(self, obj):
        if not self.closed:
            self.out += (json.dumps(obj, separators=(",", ":")) + "\n").encode()

    def flush(self):
        while self.out and not self.closed:
            try:
                n = self.sock.send(self.out)
                self.out = self.out[n:]
            except (BlockingIOError, InterruptedError):
                return
            except OSError:
                self.close()
            if len(self.out) > 2_000_000:   # lawan macet total
                self.close()

    def recv(self):
        msgs = []
        while not self.closed:
            try:
                data = self.sock.recv(65536)
            except (BlockingIOError, InterruptedError):
                break
            except OSError:
                self.close()
                break
            if not data:
                self.close()
                break
            self.inbuf += data
        while b"\n" in self.inbuf:
            line, self.inbuf = self.inbuf.split(b"\n", 1)
            try:
                msgs.append(json.loads(line))
            except ValueError:
                pass
        return msgs

    def close(self):
        if not self.closed:
            self.closed = True
            try:
                self.sock.close()
            except OSError:
                pass


class Host:
    """Membuka room: menunggu satu teman, sambil mengumumkan diri ke jaringan."""

    def __init__(self, name="Room", tcp_port=TCP_PORT, beacon_port=BEACON_PORT, magic=MAGIC, version=VERSION):
        self.name = name[:24]
        self.tcp_port, self.beacon_port, self.magic, self.version = tcp_port, beacon_port, magic, version
        self.error = None
        self.conn = None
        self.tick = 0
        self.srv = None
        self.udp = None
        try:
            self.srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.srv.bind(("", tcp_port))
            self.srv.listen(1)
            self.srv.setblocking(False)
        except OSError as e:
            self.error = f"Port {tcp_port} tidak bisa dipakai ({e.strerror or e})."
            self.close()
            return
        try:
            self.udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            self.udp.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
            self.udp.setblocking(False)
        except OSError:
            self.udp = None

    def poll(self):
        if self.error or self.conn:
            return self.conn
        self.tick += 1
        if self.udp and self.tick % 45 == 1:
            msg = json.dumps({"m": self.magic, "v": self.version, "n": self.name, "p": self.tcp_port}).encode()
            for addr in ("255.255.255.255", "<broadcast>"):
                try:
                    self.udp.sendto(msg, (addr, self.beacon_port))
                    break
                except OSError:
                    continue
        try:
            sock, addr = self.srv.accept()
            self.conn = Conn(sock)
            self.peer = addr[0]
            self.stop_listen()
        except (BlockingIOError, InterruptedError):
            pass
        except OSError as e:
            self.error = str(e)
        return self.conn

    def stop_listen(self):
        for s in (self.srv, self.udp):
            if s:
                try:
                    s.close()
                except OSError:
                    pass
        self.srv = self.udp = None

    def close(self):
        self.stop_listen()
        if self.conn:
            self.conn.close()


class Finder:
    """Mendengarkan pengumuman room di jaringan."""

    def __init__(self, beacon_port=BEACON_PORT, magic=MAGIC, version=VERSION):
        self.rooms = {}      # ip -> [nama, umur_frame]
        self.sock = None
        self.magic, self.version = magic, version
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            s.bind(("", beacon_port))
            s.setblocking(False)
            self.sock = s
        except OSError:
            self.sock = None

    def poll(self):
        for r in self.rooms.values():
            r[1] += 1
        self.rooms = {ip: r for ip, r in self.rooms.items() if r[1] < 240}
        while self.sock:
            try:
                data, addr = self.sock.recvfrom(2048)
            except (BlockingIOError, InterruptedError):
                break
            except OSError:
                break
            try:
                m = json.loads(data)
            except ValueError:
                continue
            if isinstance(m, dict) and m.get("m") == self.magic and m.get("v") == self.version:
                self.rooms[addr[0]] = [str(m.get("n", "Room"))[:24], 0]
        return self.rooms

    def close(self):
        if self.sock:
            try:
                self.sock.close()
            except OSError:
                pass
            self.sock = None


class Connector:
    """Menyambung ke host tanpa membekukan game."""

    def __init__(self, ip, port=TCP_PORT):
        self.conn = None
        self.error = None
        self.wait = 0
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.setblocking(False)
        try:
            err = self.sock.connect_ex((ip, port))
        except (OSError, ValueError) as e:
            self.error = f"Alamat tidak valid: {e}"
            return
        if err not in (0, errno.EINPROGRESS, errno.EWOULDBLOCK, errno.EALREADY,
                       getattr(errno, "WSAEWOULDBLOCK", 10035)):
            self.error = f"Gagal menyambung (kode {err})."

    def poll(self):
        if self.error or self.conn:
            return self.conn
        self.wait += 1
        import select
        try:
            _, w, x = select.select([], [self.sock], [self.sock], 0)
        except (OSError, ValueError):
            self.error = "Gagal menyambung."
            return None
        if w or x:
            err = self.sock.getsockopt(socket.SOL_SOCKET, socket.SO_ERROR)
            if err == 0 and w:
                self.conn = Conn(self.sock)
            else:
                self.error = "Host tidak menjawab. Cek IP & firewall."
                self.sock.close()
        elif self.wait > 60 * 6:
            self.error = "Waktu habis. Host tidak ditemukan."
            self.sock.close()
        return self.conn

    def close(self):
        if self.conn:
            self.conn.close()
        else:
            try:
                self.sock.close()
            except OSError:
                pass
