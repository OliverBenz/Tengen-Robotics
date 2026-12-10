"""Remove the text fields from a PNG (pixels untouched).

FreeCAD's saveImage writes the absolute file path (Title) and the camera (Description) into every screenshot, so a
render would publish the local folder and user name. Every render script calls clean() after saving; the links test
fails on a committed PNG with text fields.

    python3 hardware/lib/pngmeta.py <file.png> ...      # clean files by hand
"""
import struct
import sys
import zlib

TEXT = (b"tEXt", b"zTXt", b"iTXt", b"tIME", b"eXIf")


def chunks(data: bytes):
    """(type, body) of every chunk of a PNG."""
    i = 8
    while i < len(data):
        n, t = struct.unpack(">I4s", data[i:i + 8])
        yield t, data[i + 8:i + 8 + n]
        i += 12 + n


def text_fields(path: str) -> list:
    return [t.decode() for t, _ in chunks(open(path, "rb").read()) if t in TEXT]


def clean(path: str) -> None:
    data = open(path, "rb").read()
    if not data.startswith(b"\x89PNG\r\n\x1a\n"):
        raise ValueError(f"{path} is not a PNG")
    out = [data[:8]]
    for t, body in chunks(data):
        if t not in TEXT:
            out.append(struct.pack(">I", len(body)) + t + body + struct.pack(">I", zlib.crc32(t + body) & 0xFFFFFFFF))
    open(path, "wb").write(b"".join(out))


if __name__ == "__main__":
    for p in sys.argv[1:]:
        clean(p)
