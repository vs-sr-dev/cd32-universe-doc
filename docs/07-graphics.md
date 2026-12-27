# 7. Graphics

A 320 × 200 six-bitplane display in **Extra-Half-Brite**, 32 colour registers
at 12 bits, driven from a stored copper list with two 3,200-instruction
regions reserved for run-time patching. There is no AGA anywhere except one
register write whose value is zero.

## Read the copper list before looking at a pixel

`copper.prg` — 583 bytes on disc, 26,528 unpacked — is a stored copper list,
which makes it one of the few discs in this set where the display does not
have to be inferred. Reproduce with
`python3 tools/copperfind.py _work/unpacked/copper.prg/copper.prg.000000.bin --min 8`;
output in [notes/copper-list.txt](../notes/copper-list.txt).

```
     0  0100 0000   BPLCON0 = 0            blank
        0180 0000   COLOR00 = black
        009c 8010   INTREQ  = $8010        set COPER
    12  ffff fffe                          end of the prologue

    16  008e 4880   DIWSTRT = $4880        y=72   x=128
        0090 10c0   DIWSTOP = $10c0        y=272  x=448   -> 320 x 200
        0092 0030   DDFSTRT = $30
        0094 00d0   DDFSTOP = $d0          -> 21 fetches = 42 bytes
        0100 6200   BPLCON0 = $6200        BPU = 6, COLOR on
        0108 0002   BPL1MOD = 2
        010a 0002   BPL2MOD = 2            42 + 2 = 44 bytes per row
        0104 001b   BPLCON2 = $001b        KILLEHB (bit 9) CLEAR
        0102 00ff   BPLCON1 = $00ff        scroll 15/15
        00e0..00f6  BPL1PT..BPL6PT = $007000 $009260 $00b4c0
                                    $00d720 $00f980 $011be0
        0120..013e  SPR0PT..SPR7PT, all eight = $003754
        0180..01be  32 COLOR registers, every value <= $0fff
   318  12,802 bytes of zero  = 3,200 empty copper instruction slots
 13136  ffff fffe
 13140  a second list, 86 instructions, BPLCON0 $5200 (BPU = 5)
 13484  a third list, 61 instructions, BPLCON0 $5200
 13724  ffff fffe
 13728  12,800 more bytes of zero = 3,200 more empty slots
```

### The geometry falls out of the arithmetic

`BPL1PT` … `BPL6PT` are spaced `$2260` = **8,800 bytes**. 8,800 = 44 × 200, so
the bitmap is 44 bytes per row and 200 rows deep. `DDFSTOP − DDFSTRT` = `$a0`,
giving `$a0/8 + 1` = 21 word fetches = 42 bytes displayed, and `BPL1MOD` adds
the remaining 2 — which is exactly the check the platform checklist asks for,
and the two numbers agree. **352 pixels of bitmap, 320 displayed, 16 pixels of
hardware scroll margin**, six planes at `$007000`–`$013D00` in chip RAM.

`BPLCON1 = $00ff` scrolls both playfields by 15 pixels, which is the far end of
that margin.

### Extra-Half-Brite, and the trap the checklist warns about

`BPLCON0 = $6200` gives `BPU = ((v >> 12) & 7) | (((v >> 4) & 1) << 3)` = 6.
Six bitplanes is 64 pixel values, and there are **32** colour registers in the
list. `BPLCON2 = $001b` has bit 9 clear, so `KILLEHB` is **not** set and
values 32–63 render as the corresponding colour at half brightness.

This is the trap named in the checklist: six bitplanes with `KILLEHB` clear is
Extra-Half-Brite, which is ECS, and it is not evidence of AGA. It also has a
practical consequence — a renderer with 32 palette entries and no EHB draws
half of every picture wrong in a way that looks exactly like a bad stride and
is not one. See the picture format below.

Every one of the 32 colour values is `<= $0fff`, so the palette is **12-bit,
four bits per gun**. `LoadRGB4` and `LoadRGB32` are both never called, because
there is no operating system left to call them (see
[03-boot-chain.md](03-boot-chain.md)) — this is the fifth disc in the set where
both are zero and the first where the reason is that the OS is gone.

### Two reserved regions of 3,200 instructions each

12,802 bytes and 12,800 bytes of zero, each terminated by `ffff fffe`, each
exactly **3,200 four-byte slots**. 3,200 = 16 instructions × 200 scanlines.
Together they are **96.5 % of the file**. Two identical regions is
double-buffering, and sixteen writes per scanline is a per-line colour effect
with room for half the palette.

A copper scanner that reads `00 00 00 00` as `MOVE $000, #0` reports 3,281
instructions here and a "list" of 13,124 bytes. It is a header of 302 bytes
and a hole.

## The Blitter — the three questions, answered from the immediates

Reproduce with `python3 tools/regscan.py`; output in
[notes/registers.txt](../notes/registers.txt).

**Is there a `BLTCON1` write, and does it carry fill bits?** There are no
immediate writes to `BLTCON1` at all. Five sites do `clr.w $42(a6)` and the
rest do `move.w d6,$42(a6)` where `d6` was built by `e946 e146` — two shifts.
So `BLTCON1` carries a **B shift and nothing else**: no `FILL` bit, no `LINE`
bit, no `DESC` bit anywhere in the program. There is no polygon filler and no
line drawer on this disc.

**What is the height in `BLTSIZE` and what are the modulos?** Exactly **one**
immediate `BLTSIZE`, `$3210` = 200 rows × 16 words (256 pixels), at unpacked
offset 12,612. The other 18 `BLTSIZE` writes are computed at run time. The
modulos are the busiest Blitter registers on the disc — `BLTAMOD` and
`BLTDMOD` 25 writes each — which is what a bob engine that reblits into a
scrolling 44-byte-wide buffer looks like.

**For minterm `$CA`, read `USEA`.** All three `$CA` writes are `$0FCA`:

```
$09F0   x8   D = A                       straight copy
$0900   x2   D = 0                       clear
$0FCA   x3   minterm $CA, USEA/B/C/D on  the ordinary masked bob
$0BFA   x2   minterm $FA, USEB off       D = A + C, an OR blit
```

`$CA` with `USEA` **set** is the normal masked bob (Banshee, Fire & Ice), not
Guardian's cookie-cut, which is the same minterm with `USEA` clear and
`BLTADAT` loaded outside the loop. The minterm alone does not identify the
operation and here it is the ordinary case.

**Scope.** These counts cover `code.prg` and `intro.prg`. Some room overlays
([05-script-engine.md](05-script-engine.md)) also load `$dff000` and drive the
Blitter directly: eleven base loads in five files. The sites read so far are
`$09F0` copies and `$0FCA` masked bobs, with immediate `BLTSIZE` values of
their own.

## Where the frame ends

**Planar in, planar out — the seventh case in a row.** The Blitter writes
bitplanes, the copper displays bitplanes, and nothing converts anything. This
was the best remaining candidate for a chunky path in this set: a
point-and-click whose backgrounds are full-screen still images has no reason
to blit them, and could plausibly have kept them chunky and pushed them
through Akiko's C2P port. It does not. The pictures are stored planar, six
planes at a time, and copied in as planes.

The Akiko C2P port is untouched for the fourteenth time — but the chip is
*not*, which is a separate matter entirely: see
[09-hardware.md](09-hardware.md).

## The picture format

Two blob sizes recur across the whole volume and both are pictures:

```
48,064 bytes  x16    6 x 8,000-byte planes + 64-byte palette
64,064 bytes  x45    8 x 8,000-byte planes + 64-byte palette
```

8,000 bytes is 40 × 200 — **320 pixels wide, 200 rows, one plane per
contiguous run**, not interleaved. The palette is the last 64 bytes: 32
big-endian `$0RGB` words. **All 45 of the 64,064-byte blobs and 15 of the 16
48,064-byte blobs carry a valid 12-bit palette there**; the single exception is
one blob inside `part3.dat` at unpacked offset 107,314, which is the same size
by coincidence and is not a picture.

The 64,064 variant carries **two extra 8,000-byte planes** that are not part of
the picture. Rendered as monochrome they are unmistakable: plane 6 is a small
solid rounded rectangle, plane 7 a large solid silhouette in the shape of the
ship drawn in the picture. They are **1-bit stencils** — the walk-behind and
region masks a point-and-click needs, stored alongside the background and
costing 16 KB per screen.

Render with:

```
python3 tools/picture.py _work/unpacked/king.pak/king.pak.000000.bin king.png
python3 tools/picture.py <a 64,064 blob> bg.png --masks
```

`tools/picture.py` handles EHB. Without it the top half of every colour range
is missing and the output looks like a stride error, which is worth stating
because it cost an hour here.

### A palette for every line

The in-game backgrounds do not use the palette in their own tail. The room
carries another one, raw, right after its packed overlay:

```
16 words      colours 16-31, the same for the whole screen
200 times     a mask word, then one word for each bit set
              (bit 15 = colour 1 ... bit 1 = colour 15)
```

`code.prg` (unpacked offset 10,484) turns it into a copper list with up to
fifteen colour changes on each line, which is what the two regions of 3,200
slots are for. With half-brite on top, one background shows over 200 colours.

```
python3 tools/linepal.py <a 64,064 blob> <the raw gap> out.png
```

Checked on scene 3 against the original code running in an emulated machine:
93.0 % of the pixels are identical, against 48.4 % with the tail palette. The rest is what the game draws on top: a
door, a hatch, Boris and the pointer.
[notes/line-palettes.txt](../notes/line-palettes.txt) lists 27 such palettes,
those that start a raw gap.

`title.np` is neither size — 68,810 bytes, opening with a structured header
(`005c 0028 0050 1380 0000 0000 4231 0040 …`) rather than plane data. It is a
third format, and it is not decoded here; see
[12-open-questions.md](12-open-questions.md) item 5.

## The intro

`intro.prg` builds its own display rather than using `copper.prg`'s: a
72-instruction list at unpacked offset 6,338 writing all six bitplane pointers,
`BPLCON0 $6200`, `BPLCON2 $0009` — again `KILLEHB` clear, again EHB. Same
display mode, separate list.

## AGA

```
BPLCON3 ($106)   0 writes
BPLCON4 ($10c)   0 writes
DIWHIGH ($1e4)   0 writes
FMODE   ($1fc)   1 write, value $0000
```

One AGA register, written once, with zero. `FMODE = 0` forces 16-bit bitplane
fetch, which is what makes AGA silicon behave like ECS. That single write is
the whole of this disc's relationship with the CD32's graphics hardware: a
1994 CD32 exclusive-format release running an ECS display and telling the AGA
chipset to get out of the way.

Base loads of the custom chip register file, both forms scanned
(`tools/dffscan.py`):

```
lea $dff000,aN      (4?f9)   code.prg 33   intro.prg 7
movea.l #$dff000,aN (2?7c)   code.prg  0   intro.prg 0
raw `00 DF F0 xx`            code.prg 68   of which 33 are the base loads
                                           themselves, leaving 35 genuine
                                           absolute accesses
```
