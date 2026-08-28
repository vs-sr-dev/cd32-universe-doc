# 5. The script engine

This is the first disc in this set with a **bytecode interpreter**. Liberation
had a text generator with its own small language; Microcosm had a container
with a directory of its own; nothing so far has had a virtual machine with an
opcode set and a program counter. This one does, and there are three dispatch
mechanisms in `code.prg`, not one.

Reproduce with `python3 tools/dispatch.py _work/unpacked/code.prg/code.prg.000000.bin`;
output in [notes/dispatch.txt](../notes/dispatch.txt). All offsets below are
into the **unpacked** `code.prg` image, which is assembled at base 0 and
relocated at load — see [11-executables.md](11-executables.md) for why that
convention is the only safe one here.

## 1. The sixteen-opcode virtual machine

At unpacked offset 40,662:

```
40662  4d fa 00 12        lea.l   $12(pc), a6      ; a6 = the table, just below
40666  44 00              neg.b   d0               ; opcode -> index
40668  53 40              subq.w  #1, d0
40670  02 40 00 ff        andi.w  #$ff, d0
40674  e5 40              asl.w   #2, d0           ; four bytes per entry
40676  4e b6 00 00        jsr     (a6, d0.w)
40680  4e 75              rts
40682  60 00 00 3e        bra.w   op_FF
40686  60 00 00 48        bra.w   op_FE
       ... sixteen entries, no padding, no filler ...
```

`neg.b` then `subq.w #1` is `index = (~opcode) & 0xff`. Sixteen entries means
the interpreter is only ever entered with `index` in 0..15, so **the opcodes
are `$F0`…`$FF`** and every byte below `$F0` in a script stream is not a
command. That is the whole encoding: a high nibble of `F` marks an
instruction, everything else is inline data.

Every handler shares one shape:

* operands are read with `move.b (a0)+, d0` — `a0` is the operand pointer;
* results go to word variables in a state block addressed through `a5`;
* the handler then adds **its own instruction length** to `$62e(a5)`, which is
  therefore the **program counter**.

That last line is what makes this a VM rather than a jump table: the program
counter is data, held in a state block, and each command advances it by a
different amount.

| opcode | index | length | what the handler does |
|---|---:|---:|---|
| `$FF` | 0 | 2 | one byte operand → `$62c(a5)` |
| `$FE` | 1 | 3 | two bytes, big-endian → `$630(a5)` |
| `$FD` | 2 | 2 | one byte → `$632(a5)` |
| `$FC` | 3 | 2 | one byte × 8 → `$5e4(a5)` |
| `$FB` | 4 | 3 | two bytes → `$634(a5)`, `$636(a5)` |
| `$FA` | 5 | — | writes `BLTAMOD` and `BLTDMOD` (`$1e` each), sets up a Blitter run from `$634`/`$636` and `$8fa(a5)` |
| `$F9` | 6 | 1 | follows the pointer at `$83e(a5)`, writes three longwords at `+2/+6/+10` |
| `$F8` | 7 | 1 | `move.l #$000109D2` and `#$000111E2` into `$a`/`$e` of a record |
| `$F7` | 8 | 1 | the same with `#$0001128C` / `#$00011A9C` |
| `$F6` | 9 | 1 | the same with `#$00010E22` / `#$000111E2` |
| `$F5` | 10 | 1 | the same with `#$000116DC` / `#$00011A9C` |
| `$F4` | 11 | 1+5 | conditional pointer step, stores to `$7f6(a5)` |
| `$F3` | 12 | 4 | three operand bytes into a record at `$00013D70`, then `jsr $13cc` |
| `$F2` | 13 | 1+5 | decrements `$22(a5)` and `$3f(a5)`, clears `$61c(a5)` |
| `$F1` | 14 | 3 | two bytes → an argument, then **`jsr $0c(a6)`** through the engine vector table |
| `$F0` | 15 | 3 | two bytes → an argument, then **`jsr $180(a6)`** through the same table |

`$F8`–`$F5` are four variants of one command that differ only in a pair of
absolute constants in the `$0001xxxx` range — chip-RAM addresses inside the
program's own image. They select which of four graphics banks a subsequent
operation uses.

`$F1` and `$F0` are the interesting pair. `a6` there is `$55a(a5)` — a pointer
held in the VM's state block — and the offsets are `$0c` and `$180`. The
engine's vector table has six-byte entries (`jmp abs.l`), so those are
**entries 2 and 64** of the 123-entry export table at the head of `code.prg`.
The bytecode calls named engine routines through the same table the rest of
the program uses.

## 2. The 41-entry table, indexed by a stored displacement

At unpacked offset 16,650:

```
16642  32 34 00 04        move.w  $4(a4, d0.w), d1   ; a word out of a data record
16646  6a 14              bpl.b   +                  ; positive -> not a command
16648  44 41              neg.w   d1
16650  45 fa 00 12        lea.l   $12(pc), a2
16654  4e b2 10 00        jsr     (a2, d1.w)
...
16674  60 00 00 a2        bra.w   ...   ] 41 entries
       ...                              ] 40 distinct handlers
```

The index is not an opcode number: it is a **signed word taken straight out of
a data record**, negated, and used as a byte displacement. So the entries do
not have to be reached in order and the "table" is really a set of entry
points at known offsets. There are 41 `bra.w` entries and **40 distinct
targets** — one handler is reached from two slots.

This is the disc's object/verb dispatcher. The record it reads from (`a4`)
carries a `move.l $2e(a0),d0` link to the next record, so it walks a list.

## 3. The longword list, where the sign is the tag

At unpacked offsets 4,562 and 4,598:

```
  move.l  (a4)+, d0            ; a tag
  beq     done
  move.l  (a4)+, d1            ; a value
  tst.l   d1
  bpl.b   direct
  neg.w   d1
  movea.l $55a(a5), a6         ; the engine vector table
  jsr     (a6, d1.w)           ; negative -> a table index
  bra     next
direct:
  movea.l d1, a0
  jsr     (a0)                 ; positive -> an absolute code address
```

A script here is a list of longword pairs. **A negative value is an index into
the engine's vector table; a positive value is a code address to call
directly.** That is why the resource files carry absolute pointers like
`$00078FFC` and `$0007901A` — they are entry points into the `intro.prg` image
at `$70000`, baked into data at build time (see
[03-boot-chain.md](03-boot-chain.md)).

## What the scripts look like on disc

The bytecode is in the raw gaps between packed streams (see
[04-compression.md](04-compression.md)) and in depth-2 blobs beside the text.
A typical resource block opens with a 32-bit offset directory and continues
with 16-bit records:

```
0000 0000 0000 a12a 0000 acc2 0000 092c   <- offsets
0002 0058 0047 0046 0057 0069 0035 0235   <- 16-bit records
```

## Hotspots

The point-and-click's clickable regions are 16-bit records terminated by
`ffff`. Each ends with **two message identifiers whose high bit is set** and
begins with two, three or four geometry words — the record is variable length
and the terminator is the only delimiter. One complete table, from
`part4.dat` at unpacked offset 3,796 (13 records, 78 bytes):

```
0080 0060           8013 8014  ffff
0060 0038 0018      8013 8014  ffff
00b8 0038 0028 0028 8013 8014  ffff      <- x=184  y=56  w=40  h=40
00b8 0004 0024 0024 8013 8014  ffff
00f8 002c 0048 0048 8015 8016  ffff
00dc 001c 002c 000c 8017 8018  ffff
0109 0010 0018 0014 8017 8018  ffff
0120 0008 0020 0018 8017 8018  ffff
00f8 0014 0010 0008 8017 8018  ffff
00b8 0028 0030 000e 8017 8018  ffff
00aa 0030 000c 000c 8017 8018  ffff
001e 0080 000e 0024 8019 801a  ffff
00ae 0038 0018      801b 801c  ffff
```

Every geometry value fits a 320 x 200 screen. The message pairs are shared:
**six of the thirteen regions point at `8017`/`8018`**, four at `8013`/`8014`,
and three have a pair to themselves. Thirteen clickable regions, five distinct
responses — which is the room-building economy of the genre made visible.

**These records are also the reason a raw Akiko scan misfires on this disc.**
`00 B8 00 38` is the byte pattern of the Akiko chunky-to-planar port and it is
also the byte pattern of a hotspot at x = 184, y = 56. There are seven such
hits on the disc and four for `00 B8 00 3C`, none in code, all in resource
data. See [09-hardware.md](09-hardware.md) for how the real references are
found and where they are.

## What is not resolved

The 16-opcode VM is fully mapped; the 41-entry table's handlers are
identified only by what they touch, not by name; and the exact grammar of the
script streams — where a program starts, how a block ends, how the two
dispatch worlds interleave — is not established. There is no symbol table and
no debug string in either program to anchor it. See
[12-open-questions.md](12-open-questions.md), items 6 and 7.
