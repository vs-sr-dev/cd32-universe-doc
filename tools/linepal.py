#!/usr/bin/env python3
"""Render a room's background with its per-line palette.

The 32 colours in a picture's own tail are not what the game shows.  A room
carries a second palette, raw, right after its packed overlay (the first
longword of the overlay's header is its offset from there):

    16 words      colours 16-31, the same for the whole screen
    200 times     a mask word, then one word for each bit set: bit 15 is
                  colour 1, bit 1 is colour 15 (bit 0 is not used)

code.prg turns it into a copper list with up to fifteen colour changes on every
line (unpacked offset 10,484).  Colours 32-63 are the usual half-brite ones.

    linepal.py PICTURE.bin PALETTE.bin out.png     a 48,064 or 64,064-byte
                                                   picture and the raw gap
    linepal.py --list _work/unpacked               every room's palette, checked
"""
import os
import struct
import sys

W, H, PLANE = 320, 200, 8000


def u16(b, i):
    return struct.unpack_from('>H', b, i)[0]


def line_palettes(b, at=0):
    """200 palettes of 32 words, and the bytes used; ValueError if it is not one."""
    pal = [0] * 16 + [u16(b, at + 2 * i) for i in range(16)]
    i, out = at + 32, []
    for _ in range(H):
        mask = u16(b, i)
        i += 2
        if mask & 1:
            raise ValueError('bit 0 of a mask is set')
        for c in range(1, 16):
            if mask >> (16 - c) & 1:
                pal[c] = u16(b, i)
                i += 2
        if any(c > 0xfff for c in pal):
            raise ValueError('not a 12-bit colour')
        out.append(list(pal))
    return out, i - at


def rgb(c, half):
    r, g, b = ((c >> s & 15) * 17 for s in (8, 4, 0))
    return (r >> 1, g >> 1, b >> 1) if half else (r, g, b)


def render(pic, pals):
    px = []
    for y in range(H):
        for x in range(W):
            o, bit = y * 40 + (x >> 3), 7 - (x & 7)
            v = sum((pic[p * PLANE + o] >> bit & 1) << p for p in range(6))
            px.append(rgb(pals[y][v & 31], v & 32))
    return px


def main():
    if len(sys.argv) == 3 and sys.argv[1] == '--list':
        found = 0
        for dp, _, fn in os.walk(sys.argv[2]):
            for f in sorted(fn):
                if '.gap' not in f:
                    continue
                with open(os.path.join(dp, f), 'rb') as h:
                    b = h.read()
                try:
                    pals, n = line_palettes(b)
                except (ValueError, struct.error):
                    continue
                if n < 32 + 2 * H + 30:            # fewer colours than one full line: zeros, not a palette
                    continue
                found += 1
                used = len({c for p in pals for c in p[1:]})
                print(f'{f:44} {n:6} of {len(b):6} bytes  {used:4} colours')
        print(found, 'per-line palettes')
        return
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    from PIL import Image
    with open(sys.argv[1], 'rb') as h:
        pic = h.read()
    with open(sys.argv[2], 'rb') as h:
        pals, n = line_palettes(h.read())
    im = Image.new('RGB', (W, H))
    im.putdata(render(pic, pals))
    im.save(sys.argv[3])
    print(f'{n} bytes of palette, {len(set(im.getdata()))} colours in the picture')


if __name__ == '__main__':
    main()
