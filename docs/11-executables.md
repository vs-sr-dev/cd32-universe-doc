# 11. Executables

Four program files ship on this disc and only one of them is an AmigaDOS hunk file
the operating system can load.

| file | on disc | resident | format |
|---|---:|---:|---|
| `loader` | 40,820 | 40,820 | AmigaDOS hunk, 1 CODE hunk, 2 relocations |
| `intro.prg` | 29,996 | 37,634 | RNC ProPack 1 → **raw code at a fixed address** |
| `code.prg` | 37,841 | 84,446 | RNC ProPack 1 → **a private relocatable format** |
| `copper.prg` | 583 | 26,528 | RNC ProPack 1 → a copper list, not code |

## The address convention, and why it has to be stated

`loader` is a hunk file: its constants are hunk offsets that `LoadSeg`
relocates, except where they are not — and the relocation table is the only
thing that says which. `loader` has **two relocations, both on `$2f6`**, so
`$2f6` is a hunk offset (the read buffer) and every other constant in it,
including `$300`, `$70000` and `$dff09a`, is a literal absolute address. See
[03-boot-chain.md](03-boot-chain.md).

`code.prg` and `intro.prg` are **not** hunk files. Every offset quoted in this
documentation for them is an offset into the **unpacked image**, counting the
four-byte header where there is one. For `code.prg` that image is assembled at
base 0 and relocated at load, so an address printed by a disassembler is also
a valid image offset; for `intro.prg` it is not, because that image is
assembled for `$70000`.

## `code.prg` — a private relocatable format

84,446 bytes unpacked, laid out as:

```
      0 ..      3   u32  = 82,640, the offset of the relocation table
      4 .. 82,639   code and data, assembled at base 0        82,636 bytes
 82,640 .. 82,643   u32  = 0
 82,644 .. 82,645   u16  = 900, the relocation count
 82,646 .. 84,445   900 x u16 word offsets                     1,800 bytes
```

`4 + 2 + 900 × 2 = 1,806`, and `84,446 − 82,640 = 1,806` exactly.

A relocation entry is a **16-bit word offset**, and the byte position it fixes
is `entry × 2 + 4` — the `× 2` because the entries count words, the `+ 4`
because they are relative to the start of the code rather than the start of
the file. The first entries are 5, 8, 11, 14, 17, …, stepping by three words,
which resolves to byte offsets 14, 20, 26, 32, 38 — the operand of each
`jmp abs.l` in the export table below.

Two words per relocation instead of AmigaDOS's four, no hunk headers, no
`HUNK_END`, no memory-type flags: this is **a re-implementation of `LoadSeg`
in the smallest form that works for a single 82 KB segment**. Legends is the
other disc in this set with a front end that re-implements `LoadSeg`; this is
the second instance and the more compact one. The cost is a 128 KB ceiling —
a 16-bit word offset cannot reach further — and the image is 82,636 bytes, so
there was room but not a great deal.

The highest relocated byte offset is 72,594, and the file-name table starts at
72,682, so **everything above the last relocation is data**: names, the accent
fold table, the keyboard map and the 32-entry palette.

## The export vector table

Bytes 4–11 are `bsr.w` and `bra.w` — entry and initialisation. Then, from byte
12 to byte 749:

```
     12  4e f9 00 00 2f f2    jmp  $00002ff2.l
     18  4e f9 00 00 32 12    jmp  $00003212.l
     24  4e f9 00 00 19 f4    jmp  $000019f4.l
       ... 123 entries, six bytes each, all relocated ...
    744  4e f9 ...
```

**123 entries.** This is the engine's exported interface, reached from:

* **the 54 room overlays**, native code that calls 100 of the 123 entries (see
  [05-script-engine.md](05-script-engine.md));
* the four `jsr d16(a6)` sites in `code.prg` with positive displacements —
  12, 186, 384 and 510, i.e. entries 2, 31, 64 and 85;
* the terminal text codes `$F1` and `$F0`, which set and clear a flag by calling entries 2 and 64 through the
  table pointer held in `$55a(a5)` (see
  [05-script-engine.md](05-script-engine.md));
* the room-entry call lists, where a negative value is an index into it. No room
  on the disc has one.

So `$55a(a5)` holds the address of byte 12 of `code.prg`, and the vector table
is the boundary between the engine and everything that scripts it.

## `intro.prg`

37,634 bytes unpacked, no header and no relocation table. The first
instruction is `lea $00180000,a6` — an absolute address — so the image is
assembled for the fixed address the loader decrunches it to, `$70000`, and
nothing needs fixing up.

Its own contents, from the container walk:

```
     0 ..  7,263   code                                     7,264 bytes
 7,264 .. 12,610   RNC1 -> 10,190   English intro script
12,612 .. 18,046   RNC1 -> 10,438   French
18,048 .. 23,720   RNC1 -> 10,614   German
23,722 .. 28,984   RNC1 -> 10,272   Italian
28,985 .. 37,633   data, including the 65-byte character table  8,649 bytes
```

Four language scripts, one per stream, in the order English, French, German,
Italian — the same order the four-language blocks use everywhere else on the
disc ([06-text.md](06-text.md)).

The intro program builds its own copper list rather than using `copper.prg`'s:
72 instructions at unpacked offset 6,338, `BPLCON0 $6200`, `BPLCON2 $0009`,
six bitplane pointers. Same display mode, separate list.

## `copper.prg`

Not a program at all despite the extension: 26,528 bytes of copper
instructions, of which 25,602 are zero. Described in
[07-graphics.md](07-graphics.md).

## The three figures

Reproduce with `python3 tools/band.py _work/iso _work/unpacked`; output in
[notes/band.txt](../notes/band.txt).

```
bytes on disc      4,397,639  (4.19 MB)
bytes resident     9,217,125  (8.79 MB)   2.10x
bytes used         9,172,928  (8.75 MB)   99.5 % of resident
buffer slack          44,197  (0.5 % of resident)
```

"Resident" is the sum of the leaf blobs of the unpack tree — every RNC stream
at every one of the three nesting levels, plus the raw gaps between them. A
one-level unpack gives 5.66 MB and understates it by 38 %.

Against the platform notes' band, which is coherent **on disc**: 4.19 MB puts
this disc in the middle of the range, above Guardian's 2.25 MB floor and well
under Marvin's 13.3 MB ceiling. Read unpacked it is 8.79 MB, between
Microcosm's 9.1 and HeroQuest II's 4.09.

The **slack** figure is the fourth point on the resident-versus-used spread and
it lands at the low end: Fire & Ice 0.3 %, **Universe 0.5 %**, Banshee 3.9 %,
Dragonstone 9.1 %. Two of the four are now under 1 %, which weakens the idea
that fixed-size buffers are a general habit of the format and strengthens the
idea that they are a habit of particular tools.

Per-file, the slack is concentrated in two places and both are legible:
`copper.prg` is **48.3 %** slack (the two reserved copper regions) and
`hand.spr` is **49.3 %** (a 1,038-byte blob with 512 trailing zeros). Every
other file on the disc is under 5 %.
