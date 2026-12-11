"""Write the entry image: a 3 a.m. therapy session inside the fridge.

The onion is on the couch (a stick of butter). The therapist is a broccoli,
and it cannot stop crying, because that is what onions do to people.
"""
from pathlib import Path

ART = Path(__file__).resolve().parent / "assets" / "onion-therapy.jpg"
OUT = Path("/output/entry.png")


MAX_BYTES = 1_048_576
MAX_SIDE = 1024
# JPEG start-of-frame markers, the segments that carry the picture's size.
SOF_MARKERS = {0xC0, 0xC1, 0xC2}


def jpeg_size(data: bytes) -> tuple[int, int]:
    """Return (width, height) of a whole JPEG, or raise ValueError."""
    if not (data.startswith(b"\xff\xd8") and data.endswith(b"\xff\xd9")):
        raise ValueError("not a whole JPEG")
    at = 2
    while at + 9 < len(data) and data[at] == 0xFF:
        marker = data[at + 1]
        length = int.from_bytes(data[at + 2:at + 4], "big")
        if marker in SOF_MARKERS:
            height = int.from_bytes(data[at + 5:at + 7], "big")
            width = int.from_bytes(data[at + 7:at + 9], "big")
            return width, height
        at += 2 + length
    raise ValueError("JPEG has no size header")


def main() -> None:
    picture = ART.read_bytes()
    width, height = jpeg_size(picture)
    if len(picture) > MAX_BYTES or width > MAX_SIDE or height > MAX_SIDE:
        raise SystemExit(f"picture breaks the gate: {len(picture)} bytes, {width}x{height}")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_bytes(picture)
    print(f"wrote {OUT}: {width}x{height}, {len(picture)} bytes")


if __name__ == "__main__":
    main()
