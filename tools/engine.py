#!/usr/bin/env python3
"""The engine's tables in code.prg, and the rooms' hotspots.

    python3 tools/engine.py _work/unpacked              scenes, music, verbs, COMBINE
    python3 tools/engine.py _work/unpacked --hotspots   ... and every room's hotspots

Addresses are code.prg's own (its image is assembled at 0 after a four-byte
header, so an address here is an unpacked file offset minus 4).
"""
import os
import struct
import sys

SCENES, SCENE_COUNT = 0xfbca, 58          # word: part, or -1; long: address, or a pointer to a file name
SCENE_MUSIC, MUSIC_TRACK = 0xf9d4, 0xfa48  # scene -> music id -> CD track
OBJECTS, OBJECT_COUNT = 0xed84, 47        # 32 bytes each
RECIPES = 0xf96a                          # code, code, object, flag
MAIN_BAR, SECOND_BAR = 0x100a2, 0x10134   # word count, then handler (long) and label (word)
MUSIC_CODE = b'\x3b\x7c'                  # move.w #id, $84(a5): a room's own choice
PLAY_VECTOR = 85


def u16(b, i):
    return struct.unpack_from('>H', b, i)[0]


def s16(b, i):
    return struct.unpack_from('>h', b, i)[0]


def u32(b, i):
    return struct.unpack_from('>I', b, i)[0]


def text(b, at):
    """A record of a string table, without its four-byte header."""
    if b[at] >= 0xa6 or b[at] < 0x20:
        at += 4
    return b[at:b.index(b'\0', at)].decode('cp437').replace('\n', ' ')


def leaves(root):
    for dp, _, fn in os.walk(root):
        for f in sorted(fn):
            if f.endswith('.bin') and not os.path.isdir(os.path.join(dp, f[:-4] + '.d')):
                with open(os.path.join(dp, f), 'rb') as h:
                    yield dp, f, h.read()


def overlays(root):
    for dp, f, b in leaves(root):
        if b'\x2c\x6d\x05\x5a' in b and not f.startswith(('code', 'intro')):
            yield dp, f, b


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    root = sys.argv[1]
    with open(os.path.join(root, 'code.prg', 'code.prg.000000.bin'), 'rb') as h:
        c = h.read()[4:]
    with open(os.path.join(root, 'all.all', 'all.all.000000.bin'), 'rb') as h:
        t = h.read()

    def label(i):
        return text(t, u32(t, 4 * i)) if i < 108 else '?'

    def track(i):
        return s16(c, MUSIC_TRACK + 2 * i) if 0 <= i < 40 else -1

    print('=== scenes: where they are, and their music ===')
    used = set()
    for s in range(SCENE_COUNT):
        part, at = u16(c, SCENES + 6 * s), u32(c, SCENES + 6 * s + 2)
        if part != 0xffff:
            where = f'part{part + 1}.dat + {at - 0x32b5a}'
        elif 0x11d00 <= at < 0x11e00:
            where = c[at:c.index(b'\0', at)].decode('ascii')
        else:
            where = f'nothing (${at:x})'
        n = track(s16(c, SCENE_MUSIC + 2 * s))
        used.add(n)
        print(f'  {s:2}  {where:22} track {n if n > 0 else "-"}')
    vector = b'\x4e\xae' + struct.pack('>H', PLAY_VECTOR * 6)
    for _, _, b in overlays(root):
        for i in range(0, len(b) - 5, 2):
            if b[i:i + 2] == MUSIC_CODE and u16(b, i + 4) == 0x84:
                used.add(track(u16(b, i + 2)))
            if b[i:i + 4] == vector:
                for k in range(2, 14, 2):
                    if b[i - k] == 0x70:
                        used.add(track(b[i - k + 1]))
                        break
                    if b[i - k:i - k + 2] == b'\x30\x3c':
                        used.add(track(u16(b, i - k + 2)))
                        break
    used = sorted(n for n in used if n > 1)
    print(f'  CD tracks named by a scene or a room: {len(used)} -- {used}')

    print('\n=== verbs that have a button ===')
    for name, at in (('main bar', MAIN_BAR), ('second bar', SECOND_BAR)):
        print(f'  {name}: ' + ', '.join(f'{label(u16(c, at + 6 + 6 * k))} (${u32(c, at + 2 + 6 * k):x})'
                                        for k in range(u16(c, at))))

    print('\n=== COMBINE ===')
    names = {}
    for k in range(OBJECT_COUNT):
        r = OBJECTS + 32 * k
        names.setdefault(u16(c, r + 28), label(u16(c, r + 26)))
    i = RECIPES
    while u16(c, i) < 0x8000:
        a, b, made, _ = (u16(c, i + 2 * k) for k in range(4))
        print(f'  {names.get(a)} + {names.get(b)} -> {label(u16(c, OBJECTS + 32 * made + 26))}')
        i += 8

    if '--hotspots' not in sys.argv:
        return
    print('\n=== hotspots: x y w h, code, action, flags, name ===')
    for dp, f, b in overlays(root):
        if not u32(b, 0x4c) or not u32(b, 0x50):
            continue
        following = next(x for x in sorted(os.listdir(dp)) if x.endswith('.bin') and '.gap' not in x)
        with open(os.path.join(dp, following), 'rb') as h:
            tx = h.read()
        print(f)
        i = u32(b, 0x4c) - 0x78000
        while u16(b, i) < 0x8000:
            x, y, w, h, _, name, _, code, action = (u16(b, i + 2 * k) for k in range(9))
            label_ = text(tx, u32(tx, 4 * (name & 0x7fff))) if name & 0x8000 else label(name)
            print(f'  {x:4} {y:4} {w:4} {h:4}  {code:3} {action:3}  {u32(b, i + 18):08x}  {label_[:40]}')
            i += 22


if __name__ == '__main__':
    main()
