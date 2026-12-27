# 9. Hardware

## Akiko — three predictions, one of them wrong

Written down before the scan, following the checklist:

| | prediction | result |
|---|---|---|
| `$00B80000` as a pointer load | negative (1 of 13 discs) | **POSITIVE — 3 sites** |
| `$00B80038` / `$00B8003C`, the C2P port | negative (0 of 13) | negative, 0 of 14 |
| `$C0DE0000`, the identification constant | negative (0 of 13) | negative, 0 of 14 |

The pointer-load prediction was wrong, and the reason it was wrong is worth
more than the result: **the scan this set has been carrying looked at two of
the eight address registers.** `tools/akiko.py`, inherited from Guardian,
matches `41f9` (`lea …, a0`) and `2c7c` (`movea.l #…, a6`). Universe loads the
Akiko base into **a5** (`4bf9`) and **a2** (`45f9`), and both forms were
invisible to it.

`tools/akiko2.py` scans all eight forms of both instructions:

```
=== Akiko base/pointer loads (all 8 address registers) ===
  code.prg    off 43940   lea $00B80000, a5
  code.prg    off 47508   lea $00B80000, a5
  code.prg    off 50200   lea $00B80030, a2
  code.prg    off 50316   lea $00B80030, a2
  intro.prg   off 31708   lea $00B80000, a5

=== byte-pattern counts (context only) ===
  B80038         7
  B8003C         4
  C0DE0000       0
  bare 00B800xx  498
```

**The chunky-to-planar port is genuinely zero for the fourteenth time.** The
seven `00 B8 00 38` hits and four `00 B8 00 3C` hits are in resource files that
contain no code at all; every one of them is a hotspot rectangle whose x
coordinate is 184 and whose y coordinate is `$38` or `$3C` — see
[05-script-engine.md](05-script-engine.md) for a whole table of them. That is a
new false positive for the collection, and a fitting one for a point-and-click:
on the earlier discs the pattern was ProTracker's period table and a planar
sprite mask, and here it is a screen coordinate.

So Akiko is **driven** on 2 of 14 discs (Dragonstone and this one), and its C2P
port is untouched on 14 of 14. Those remain two separate columns and this disc
is the clearest demonstration yet of why: it uses the chip hard, for two
different jobs, and never once for graphics.

## `$B80030` — the CD32's EEPROM, driven by hand

This is new to the set. Two sites in `code.prg` load `$00B80030` into `a2` and
`$00BFE001` — CIA-A's port register — into `a1`, and then bit-bang I²C:

```
50190  48 e7 70 e0        movem.l  d1-d3/a0-a2, -(a7)
50194  43 f9 00 bf e0 01  lea.l    $bfe001.l, a1
50200  45 f9 00 b8 00 30  lea.l    $b80030.l, a2
50206  20 01              move.l   d1, d0
50208  61 00 00 da        bsr.w    send_byte
50212  e0 58              ror.w    #8, d0
50214  61 00 01 54        bsr.w    clock_out
50218  61 00 01 ec        bsr.w    wait_ack
50222  6b 4c              bmi.b    fail                ; NAK
50224  e1 58              rol.w    #8, d0
        ...
50238  08 c0 00 08        bset.b   #8, d0              ; the read/write bit
        ...
50260  10 c0              move.b   d0, (a0)+           ; a byte arrives
50262  52 41              addq.w   #1, d1              ; next address
```

Address counter, read/write bit, clocked-out bytes, an acknowledge test that
branches on the sign bit — this is a serial EEPROM driver, and `$B80030` is
the port Akiko exposes for the CD32's 1 KB non-volatile store.

**Every other disc in this set that saves anything does it through
`nonvolatile.library`** — eight of them, with a password scheme on three more.
This one cannot: the library lives in ROM behind an Exec that the loader
switched off. So it talks to the EEPROM itself, over I²C, in the ~560 bytes
from unpacked offset 50,190 to about 50,750 — entry, byte send, clock out,
acknowledge test and byte receive, four subroutines and a caller.

That makes Universe the first disc here with a **save system that is a device
driver**, and it is a direct consequence of the boot chain: kill the OS at
`loader` and every service you wanted comes back as something you have to
write.

### What a save holds

The driver keeps the console's own file system: the magic `$0056A900`, which it
writes itself on a blank memory, then a file `SAVEGAME` for the application
`UNIVERSE`. There is one save, of 180 bytes:

| offset | what |
|---:|---|
| `$08` | scene |
| `$0A` `$0C` `$0E` | Boris: x, height, depth |
| `$10` | the way he faces |
| `$12` | 256 game flags, one bit each |
| `$32` | 47 objects, two bits each: where it was, gone, or moved |
| `$42` | five bytes for each moved object: scene, x, y |
| `$74`–`$8D` | the view, and the room's current map and hotspots, as pointers |
| `$8E` | the inventory, one bit for each object |
| `$98` | the music |

The list at `$42` has room for ten objects before it runs into `$74`, which has
already been written, and nothing checks. Whether a game can get that far has
not been tried.

### A failed load starts the room again

Loading calls the driver, and when it answers with a negative number the menu
should stay as it was. The error is lost one routine later. Addresses in
`code.prg`, which are the unpacked offsets less four:

```
096b2  bsr.w  load
096b6  bmi.b  096ee              ; failed? tidy up and leave
096b8  ...                       ; loaded: go to the scene in $5a0(a5)

       load, when the driver has failed:
0995a  bsr.w  0679a              ; close the menu
0995e  sf.b   $4(a5)             ; does not touch the flags
09962  rts

0679a  ...
067ac  move.w #$1, $76(a5)       ; clears N
067b2  rts
```

The caller tests a flag that `$67AC` has just cleared, takes the load for a good
one, and goes to the scene the player is already in: the room begins again, with
its arrival text. On the console it takes a Load with nothing saved to see it.
`RESTORE GAME`, on the restart screen (scene 57), has the same test at `$96FC`
and the same fault. Saving is not affected: it tests the driver's answer itself,
at `$9988`.

Reproduced by running the game with a blank memory.

## The pad, and a keyboard that cannot be there

```
JOY0DAT  ($00A)   x1
JOY1DAT  ($00C)   x1
POTGOR   ($016)   x2 read
POTGO    ($034)   x2 write
$BFE001           CIA-A port A, in the EEPROM driver
$BFED01           CIA-B interrupt control, in the CD driver
```

`JOY0DAT` belongs to a mouse routine that nothing calls
([05-script-engine.md](05-script-engine.md)). Both joystick data registers and the `POTGO`/`POTGOR` pair — the standard
CD32 pad read, clocking the extra buttons out of the potentiometer lines. Both
ports are touched, as on Guardian.

And then, at unpacked offset 73,348 in `code.prg`, immediately after the
accent-folding table, 65 bytes indexed by **Amiga raw key code**:

```
$00  20 31 32 33 34 35 36 37 38 39 30 2d 2b 5c 20 30    1234567890-+\ 0
$10  51 57 45 52 54 59 55 49 4f 50 5b 5d 20 31 32 33   QWERTYUIOP[] 123
$20  41 53 44 46 47 48 4a 4b 4c 3b 27 23 20 34 35 36   ASDFGHJKL;'# 456
$30  20 5a 58 43 56 42 4e 4d 2c 2e 2f 20 20 37 38 39    ZXCVBNM,./  789
$40  20                                                 
```

Every index lands where the Amiga's keyboard matrix puts it: `$01`–`$0A` the
number row, `$0B`–`$0D` the three keys right of it, `$0F`/`$1D`–`$1F`/`$2D`–
`$2F`/`$3D`–`$3F` the numeric keypad, `$10`–`$1B` the top letter row, `$20`–
`$2B` the home row, `$31`–`$3A` the bottom row. Two entries date it and place
it: `$0C` is `+` where a US Amiga has `=`, and `$2B` is `#`, the key a US
layout does not have. This is a **UK/European Amiga keyboard map**.

A CD32 has no keyboard port. The table is there because the code that reads it
is there, and the code that reads it is there because this game was written
for a machine with a keyboard — see [10-leftovers.md](10-leftovers.md), where
the string it feeds (`Please type file name and press return.`) is waiting for
it.

## AGA

One write, `FMODE = $0000`. No `BPLCON3`, no `BPLCON4`, no `DIWHIGH`. Full
detail in [07-graphics.md](07-graphics.md).

## Summary against the set

| | Universe |
|---|---|
| Akiko `$B80000` driven | **yes** — 2 of 14 discs |
| Akiko C2P `$B80038`/`$B8003C` | no — 0 of 14 |
| Akiko `$C0DE0000` | no — 0 of 14 |
| Akiko `$B80030` (I²C EEPROM) | **yes — first in the set** |
| AGA registers | `FMODE = 0` only |
| Chip RAM assumed | 2 MB (`$200000` as top of memory) |
| Save system | EEPROM over hand-written I²C, no `nonvolatile.library` |
| Pad | both ports, `POTGO`/`POTGOR` |
| Keyboard | a full UK map, on a console that has none |
