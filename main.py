#!/usr/bin/env python3
"""The World Today - Saturday 5 December 2026, in one image.

The seven stories on the front page (entry.png):

1. LEAD - F-16 down in the Gulf: a US F-16 crashed near the Strait of
   Hormuz; the pilot ejected and was rescued by a US drone boat off Oman.
   The cause is disputed.
2. A truck fire inside a highway tunnel in Fujian, China, killed at
   least 26 people.
3. Militants stormed the Reko Diq copper-gold mine in Balochistan,
   Pakistan, seizing about 30 hostages; five people were killed.
4. US employers unexpectedly cut 6,000 jobs in November (forecast was a
   90,000 gain); unemployment dipped to 4.0% ahead of the Fed meeting.
5. AI and chip stocks slid on Friday: Nvidia fell 7.8% after delaying a
   filing; the Nasdaq dropped 2.37% and the S&P 500 1.47%.
6. Opposition leader Edmundo Gonzalez returned to Venezuela from exile
   in Spain after more than two years, to cheering crowds.
7. At least 23 migrants, among them four children, died when their boat
   sank off the Tunisian coast.

This script validates entry.png (PNG signature, IHDR, exactly
1024x1024, bit depth 8 / colour type 3, size <= 1 MiB, IEND trailer)
and copies it byte for byte to $MAKEFUN_OUTPUT_DIR/entry.png
(default /output/entry.png).
"""

import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")
MAX_SIZE = 1048576
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
IEND_CHUNK = b"\x00\x00\x00\x00IEND\xaeB`\x82"


def fail(message):
    raise SystemExit("entry.png validation failed: " + message)


def validate(data):
    if len(data) > MAX_SIZE:
        fail("file is %d bytes, over the %d-byte limit" % (len(data), MAX_SIZE))
    if not data.startswith(PNG_SIGNATURE):
        fail("missing PNG signature")
    # First chunk must be IHDR: length(4) + "IHDR"(4) + 13 bytes of data.
    if len(data) < 8 + 8 + 13:
        fail("file too short to contain an IHDR chunk")
    ihdr_len = struct.unpack(">I", data[8:12])[0]
    if data[12:16] != b"IHDR" or ihdr_len != 13:
        fail("first chunk is not a 13-byte IHDR")
    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != (1024, 1024):
        fail("dimensions are %dx%d, expected 1024x1024" % (width, height))
    bit_depth, colour_type = data[24], data[25]
    if bit_depth != 8:
        fail("bit depth is %d, expected 8" % bit_depth)
    if colour_type != 3:
        fail("colour type is %d, expected 3 (palette)" % colour_type)
    if not data.endswith(IEND_CHUNK):
        fail("missing proper IEND trailer")


def main():
    with open(SRC, "rb") as fh:
        data = fh.read()
    validate(data)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, "entry.png")
    with open(dest, "wb") as fh:
        fh.write(data)
    print("wrote %s (%d bytes)" % (dest, len(data)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
