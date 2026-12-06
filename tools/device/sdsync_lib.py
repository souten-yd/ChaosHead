import zlib

def sha(d, path):
    r = d.cmd("sdsha " + path, timeout=120)
    return r.split()[2] if r.startswith("OK") else None


def put(d, path, data):
    crc = zlib.crc32(data) & 0xFFFFFFFF
    d.ser.reset_input_buffer()
    d.send("sdput %s %d %08x" % (path, len(data), crc))
    while True:
        ln = d.readline(timeout=10)
        if ln.startswith(b"READY "):
            block = int(ln.split()[1])
            break
        if ln.startswith(b"ERR"):
            raise IOError(ln.decode())
        if not ln:
            raise TimeoutError("sdput ready")
    for o in range(0, len(data), block):
        d.ser.write(data[o:o + block])
        ack = d.ser.read(1)
        if ack != b".":
            rest = (ack + d.readline(timeout=2)).decode(errors="replace")
            raise IOError("sdput: " + rest)
    r = d.readline(timeout=30).decode()
    if not r.startswith("OK"):
        raise IOError("sdput: " + r)


