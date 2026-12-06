"""ChaosHead CoreS3 の USB シリアル（115200）の共通部品。pyserial が要る: ~/.platformio/penv/bin/python tools/device/xxx.py

開く前に DTR/RTS を落とす（開いただけで ESP32-S3 がリセットされないように）。
ポートは --port か環境変数 CHAOS_PORT で必ず確かめて指定する（/dev/ttyACM0 が CoreS3 とは限らない: M5BootLoader の docs/rules.md）。
"""
import glob, os, sys, time, zlib, json

try:
    import serial
except ImportError:
    sys.exit("pyserial が無い。~/.platformio/penv/bin/python で実行する")

REPLY_PREFIX = (b"OK", b"ERR", b"{", b"SHOT ", b"DATA ", b"READY ", b"BENCH ", b"SOAK", b"END")


def default_port():
    p = os.environ.get("CHAOS_PORT")
    if p:
        return p
    found = sorted(glob.glob("/dev/ttyACM*"))
    if len(found) == 1:
        sys.stderr.write("警告: --port 未指定。唯一の %s を使う（機器を確かめること）\n" % found[0])
        return found[0]
    sys.exit("--port か CHAOS_PORT を指定する（見つかった: %s）" % (found or "なし"))


def add_port_arg(ap):
    ap.add_argument("--port", default=None, help="例 /dev/ttyACM0（環境変数 CHAOS_PORT でも可）")


class Dev:
    def __init__(self, port=None, timeout=5.0):
        port = port or default_port()
        if "://" in port:
            # bridge.py の socket://127.0.0.1:7781 など。開き直しても機器はリセットされない
            self.ser = serial.serial_for_url(port, timeout=timeout)
        else:
            # 注意: USB-Serial-JTAG は開くたびにリセットされることがある（実機で確認）。続けて操作するときは bridge.py を使う
            self.ser = serial.Serial()
            self.ser.port = port
            self.ser.baudrate = 115200
            self.ser.timeout = timeout
            self.ser.dtr = False
            self.ser.rts = False
            self.ser.open()
        self.ser.reset_input_buffer()

    def close(self):
        self.ser.close()

    def send(self, line):
        self.ser.write(line.encode() + b"\n")
        self.ser.flush()

    def readline(self, timeout=None):
        if timeout is not None:
            old = self.ser.timeout
            self.ser.timeout = timeout
        try:
            return self.ser.readline().rstrip(b"\r\n")
        finally:
            if timeout is not None:
                self.ser.timeout = old

    def read_exact(self, n, timeout=10.0):
        buf = bytearray()
        end = time.time() + timeout
        while len(buf) < n and time.time() < end:
            chunk = self.ser.read(min(4096, n - len(buf)))
            buf += chunk
        if len(buf) != n:
            raise IOError("short read %d/%d" % (len(buf), n))
        return bytes(buf)

    def cmd(self, line, timeout=10.0, until=None):
        """1 行送り、返事の行（OK / ERR / JSON / ...）を返す。ログの行は読み飛ばす。until=b'END' なら END までの行を返す"""
        self.ser.reset_input_buffer()
        self.send(line)
        end = time.time() + timeout
        lines = []
        while time.time() < end:
            ln = self.readline(timeout=max(0.1, end - time.time()))
            if not ln:
                continue
            if until is not None:
                lines.append(ln.decode(errors="replace"))
                if ln.startswith(until) or ln.startswith(b"ERR"):
                    return lines
                continue
            if ln.startswith(REPLY_PREFIX):
                return ln.decode(errors="replace")
        raise TimeoutError("no reply to %r" % line)

    def stats(self):
        r = self.cmd("stats")
        return json.loads(r)


def png_rgb(width, height, rgb):
    """RGB888 の生バイトから PNG のバイト列を作る（PIL 不要）"""
    raw = b"".join(b"\x00" + rgb[y * width * 3:(y + 1) * width * 3] for y in range(height))

    def chunk(tag, data):
        c = struct = len(data).to_bytes(4, "big") + tag + data
        return c + zlib.crc32(tag + data).to_bytes(4, "big")

    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", width.to_bytes(4, "big") + height.to_bytes(4, "big") + b"\x08\x02\x00\x00\x00") + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b"")


def rgb565le_to_rgb888(data):
    out = bytearray(len(data) // 2 * 3)
    for i in range(len(data) // 2):
        v = data[2 * i] | data[2 * i + 1] << 8
        r, g, b = (v >> 11) & 31, (v >> 5) & 63, v & 31
        out[3 * i] = r << 3 | r >> 2
        out[3 * i + 1] = g << 2 | g >> 4
        out[3 * i + 2] = b << 3 | b >> 2
    return bytes(out)


def take_shot(dev, timeout=20.0, lcd=False):
    """shot を取り、(幅, 高さ, RGB565LE のバイト列) を返す。crc を確かめる"""
    dev.ser.reset_input_buffer()
    dev.send("shot lcd" if lcd else "shot")
    end = time.time() + timeout
    while time.time() < end:
        ln = dev.readline(timeout=1.0)
        if ln.startswith(b"SHOT "):
            _, w, h, fmt, n = ln.decode().split()
            data = dev.read_exact(int(n), timeout=timeout)
            tail = b""
            while time.time() < end and not tail.startswith(b"SHOTEND"):
                tail = dev.readline(timeout=2.0)
            crc = int(tail.split()[1], 16) if tail.startswith(b"SHOTEND") else None
            if crc != zlib.crc32(data) & 0xFFFFFFFF:
                raise IOError("shot crc mismatch (device %s, host %08x)" % (crc, zlib.crc32(data) & 0xFFFFFFFF))
            return int(w), int(h), data
    raise TimeoutError("no SHOT header")
