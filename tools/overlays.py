#!/usr/bin/env python3
"""Find the native 68000 room overlays, prove their load address, measure them.

Each room of the game is a small blob of header, tables, animation data and
**68000 machine code**, assembled for one fixed address.  Three measurements:

1. which blobs are overlays: they contain `movea.l $55a(a5),a6` followed by
   `jsr d16(a6)`, the call into code.prg's 123-entry vector table;
2. the load address: for each candidate base, count the longwords in
   $70000..$7FFFF that land inside their own blob on the word right after an
   `rts`.  Only the true base scores;
3. how much code there is, by recursive descent.  A run is kept only if it
   reaches rts/rte/bra/jmp without leaving the blob, so the figure is
   conservative; it is an automatic estimate, not a verified listing.

It also counts the information-terminal pages and the control codes in them
(docs/05-script-engine.md, section 2).

Usage: python3 tools/overlays.py _work/unpacked
"""
import os
import struct
import sys
from collections import Counter

from capstone import Cs, CS_ARCH_M68K, CS_MODE_BIG_ENDIAN, CS_MODE_M68K_020

MD = Cs(CS_ARCH_M68K, CS_MODE_BIG_ENDIAN | CS_MODE_M68K_020)
VECTOR_LOAD = b'\x2c\x6d\x05\x5a'            # movea.l $55a(a5), a6
RTS = b'\x4e\x75'
ENTRIES = 123
CODE_LEN = {0xff: 2, 0xfe: 3, 0xfd: 2, 0xfc: 2, 0xfb: 3, 0xfa: 1, 0xf8: 1,
            0xf7: 1, 0xf6: 1, 0xf5: 1, 0xf3: 4, 0xf1: 3, 0xf0: 3}
CODE_ALIGNED = {0xf9: 13, 0xf4: 5, 0xf2: 5}  # +1 when the operand is odd


def u16(b, i):
    return struct.unpack_from('>H', b, i)[0]


def u32(b, i):
    return struct.unpack_from('>I', b, i)[0]


def branch_target(addr, b):
    """Target of a Bcc/BRA/BSR/DBcc from its bytes, or None (see dis68k.py)."""
    op = u16(b, 0)
    if op >> 12 == 6:
        d = op & 0xff
        if d == 0:
            return addr + 2 + struct.unpack_from('>h', b, 2)[0]
        return addr + 2 + (d - 256 if d > 127 else d)
    if op & 0xf0f8 == 0x50c8:
        return addr + 2 + struct.unpack_from('>h', b, 2)[0]
    return None


def leaves(root):
    for dp, _, fn in os.walk(root):
        for f in sorted(fn):
            p = os.path.join(dp, f)
            if f.endswith('.bin') and not os.path.isdir(p[:-4] + '.d'):
                with open(p, 'rb') as h:
                    yield f, h.read()


def engine_calls(b):
    """Offsets of jsr d16(a6) whose displacement is a vector-table entry."""
    return [i for i in range(0, len(b) - 3, 2)
            if b[i:i + 2] == b'\x4e\xae' and u16(b, i + 2) % 6 == 0
            and u16(b, i + 2) < ENTRIES * 6]


def descend(b, seeds, end):
    seen, work = {}, list(seeds)
    while work:
        pc, run, todo, ok = work.pop(), [], [], True
        while pc not in seen:
            ins = next(MD.disasm(b[pc:pc + 10], pc, 1), None) if pc < end else None
            if ins is None or ins.mnemonic.startswith('dc'):
                ok = False
                break
            run.append((pc, ins.size))
            t = branch_target(pc, b[pc:pc + 6])
            if t is not None:
                if not 0 <= t < end or t % 2:
                    ok = False
                    break
                todo.append(t)
            pc += ins.size
            if ins.mnemonic.split('.')[0] in ('rts', 'rte', 'bra', 'jmp'):
                break
        if ok:
            seen.update(run)
            work += todo
    return seen


def after_rts(b, end):
    return [i + 2 for i in range(0, end - 1, 2) if b[i:i + 2] == RTS]


def terminal_pages(b):
    """Text pages opening FA FF 18, walked with each code's own length."""
    i = 0
    while (i := b.find(b'\xfa\xff\x18', i)) >= 0:
        j, codes, chars = i, Counter(), 0
        while j < len(b) and b[j]:
            x = b[j]
            if x >= 0xf0:
                codes[x] += 1
                j += (CODE_ALIGNED[x] + ((j + 1) & 1) if x in CODE_ALIGNED
                      else CODE_LEN[x])
            else:
                chars += 1
                j += 1
        if chars >= 8:
            yield codes
            i = j
        else:
            i += 3


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    all_blobs = list(leaves(sys.argv[1]))
    rooms = [(f, b) for f, b in all_blobs
             if VECTOR_LOAD in b and engine_calls(b)
             and not f.startswith(('code.prg', 'intro.prg'))]

    print('=== load address: longwords in $70000..$7FFFF ===')
    ptrs = [(b, u32(b, i)) for _, b in rooms for i in range(0, len(b) - 3, 2)
            if 0x70000 <= u32(b, i) < 0x80000 and not u32(b, i) & 1]
    score = {}
    for base in range(0x70000, 0x7c000, 0x100):
        ins = [(b, v - base) for b, v in ptrs if 2 <= v - base < len(b)]
        score[base] = (sum(b[o - 2:o] == RTS for b, o in ins), len(ins))
    for base, (hit, ins) in sorted(score.items(), key=lambda x: -x[1][0])[:4]:
        print(f'  base ${base:05x}   after an rts {hit:5}   '
              f'inside the blob {ins:5} of {len(ptrs)}')

    print('\n=== native code per overlay (conservative) ===')
    total, used = Counter(), Counter()
    for f, b in rooms:
        calls = engine_calls(b)
        seen = descend(b, calls + after_rts(b, len(b)), len(b))
        rts = sum(b[a:a + 2] == RTS for a in seen)
        used.update(u16(b, i + 2) // 6 for i in calls if i in seen)
        total.update(blob=len(b), code=sum(seen.values()), ins=len(seen), rts=rts)
        print(f'  {sum(seen.values()):6} of {len(b):6} bytes {len(seen):5} ins '
              f'{rts:4} rts  {f}')
    print(f'  {len(rooms)} overlays, {total["blob"]} bytes, of which code '
          f'{total["code"]}: {total["ins"]} instructions, {total["rts"]} rts')
    print(f'  engine vector entries called: {len(used)} of {ENTRIES}')

    print('\n=== code.prg ===')
    c = next(b for f, b in all_blobs if f == 'code.prg.000000.bin')
    seeds = [u32(c, 12 + 6 * i + 2) + 4 for i in range(ENTRIES)]
    seeds += [0x4122 + 4 * i for i in range(41)] + [0x9eea + 4 * i for i in range(16)]
    seen = descend(c, seeds + after_rts(c, 72594), 72594)
    print(f'  {len(seen)} instructions, {sum(seen.values())} bytes')

    print('\n=== information-terminal pages ===')
    pages, codes = 0, Counter()
    for f, b in all_blobs:
        if f.startswith(('code.prg', 'intro')):
            continue
        for p in terminal_pages(b):
            pages += 1
            codes.update(p)
    print(f'  {pages} pages (all languages);',
          '  '.join(f'${k:02X} x{v}' for k, v in sorted(codes.items(), reverse=True)))


if __name__ == '__main__':
    main()
