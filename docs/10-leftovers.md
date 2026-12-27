# 10. Leftovers

What the disc kept that it did not need, and what it says about the people who
made it.

## Eighteen files the executable names and the disc does not have

`code.prg` carries a flat table of NUL-terminated file names at unpacked
offset 72,682. Every name in it exists on the disc — `part1.dat` through
`part19.dat`, the seven `scene*.dat`, `king.dat`, `king.pak`, `title.np`,
`fmem.pak`, `boris.spr`, `menu.dat` and the rest — until the table reaches
`title.np`, and then:

```
73092  block1_1.np
73104  block2_1.np
73116  block2_2.np
73128  block2_3.np
73140  block3_1.np
73152  block3_2.np
73164  block3_3.np
73176  block3_4.np
73188  block3_5.np
73200  block5_1.np      <- block 5
73212  block5_2.np
73224  block5_3.np
73236  block5_4.np
73248  block4_1.np      <- then block 4
73260  block4_2.np
73272  block4_3.np
73284  block4_4.np
73296  capt.np
```

**Eighteen names, none of which is anywhere in the volume.** They use the
`.np` extension of `title.np`, which is a picture file (see
[07-graphics.md](07-graphics.md)), and they are grouped: one block-1 picture,
three block-2, five block-3, four block-4 and four block-5.

Two things sharpen it. First, the rest of the table is exact — the seven
`scene*.dat` entries name precisely the seven scene files that exist, gaps and
all, so this is not a table that lists optimistically. Second, **`block5` is
listed before `block4`**, which is the signature of a table edited by hand
rather than generated.

`capt.np` — "caption" — sits at the end, alone.

Whether these were cut from this release or belong to a sibling release is not
decidable from this disc: nothing else references them, and the table gives no
index, count or presence flag. But the executable that shipped still asks for
them by name. The table holds **56 game-file names** and 18 of them —
**32 %** — point at nothing.

## A complete floppy save system on a console with no floppy drive

`all.all`, slots 101–107:

```
101  Load File
102  Save File
103  Please insert a save game disk.
104  This is not a save disk. Press 'Y' to format disk
105  Cannot format game disk!
106  Cannot save any more on disk!
107  Please type file name and press return.
```

and slot 25 is the menu entry that reaches them: `DISK I/O`.

A disk-swap prompt, a disk-format prompt with a `Y` confirmation, an
out-of-space message and a **free-text filename entry**. The CD32 has no
floppy drive and no keyboard. Forty bytes further into `code.prg` is the
**UK Amiga keyboard map** that would service that last prompt
([09-hardware.md](09-hardware.md)).

The save system that actually runs is the one described in
[09-hardware.md](09-hardware.md): a hand-written I²C driver for the CD32's
serial EEPROM, at `$B80030`. So this disc carries **two save systems**, one of
which cannot possibly work on the hardware it shipped on, complete with its
own menu label and its own keyboard driver. The one that does run has a bug of
its own: [a failed load starts the room again](09-hardware.md#a-failed-load-starts-the-room-again).

That is a third independent trace of an earlier release, alongside the two
below.

## The game talks about its own PC version

From the intro script, Italian block, unpacked `intro.prg` offsets 4,187 and
5,250:

```
versione di UNIVERSE su P.C.
versione PC di UNIVERSE.
```

The intro is a comedy piece in which the hero's uncle demonstrates a machine;
the script names a PC release of the game inside the game. It is in all four
languages.

## `1meg.pak` and `fmem.pak`

Two resource files named after memory configurations — one megabyte, and fast
memory. Neither concept applies to a CD32, which has two megabytes of chip RAM
and nothing else. These are A500/A1200 build variants that kept their names.

## The loader's 40 KB of nothing

`loader` is 40,820 bytes and 757 of them are code. The other 40,003 are a read
buffer declared inside `HUNK_CODE` instead of as a BSS hunk, so they were
assembled, linked and pressed as zeros. It is 0.8 % of the whole data track,
and it is the second-largest block of nothing on the disc after the
232-sector trailing run.

The `Read()` that fills it asks for **131,072 bytes into a 40,002-byte
buffer**. `intro.prg` is 29,996 bytes so it never fired, but any future build
of `intro.prg` over 40,002 bytes would have written past the end of the
loader's own hunk. A bug that shipped and could not be triggered.

## `Iniverse CD32`

The PVD's application identifier. `U` and `I` are adjacent keys. Nothing on
either console reads the field, so nothing caught it.

## The backtick

`icons.all` slot 5:

```
A piece of highly reflective metal.  How it ended up in that ventilation
duct is anybody`s guess.
```

A backtick where an apostrophe belongs — one key to the left. The rest of
`icons.all` uses `'` correctly, so it is a typing slip in one description out
of 39 that got through proofreading in four languages.

## Empty slots, and four that are empty in every copy

23 of 2,109 string-table slots hold no text. Two of them — `icons.all` slots
**0 and 22** — are **null pointers**, the only two on the disc, in the table of
inventory descriptions: two objects the player can be told nothing about. The
other 21 are records that exist and point at a zero-length string.

The interesting ones are not scattered. Two `part` files carry the same
**star-map gazetteer**, the table behind the ship's navigation console, and the
two copies are identical entry for entry except for slots 8, 9 and 10 — the
three destinations that chapter lets you plot a course to:

```
slot   part3.dat                        part14.dat
   0   In no time the PTV space vehicle is hurtling ...   (same)
   4   Monitor / Console / Planet                         (same)
   8   Balkamos 7                       Daarlor-Korv
   9   Jor-Slev 4                       Siruf 2
  10   Loksass 3                        Ankarlon 5
  11   Laying in course to ...                            (same)
  12   -- EMPTY --                      -- EMPTY --
  13   -- EMPTY --                      -- EMPTY --
  14   <ff><ff> and no text             <ff><ff> and no text
  15   -- EMPTY --                      -- EMPTY --
  16   The Plexus ...                                     (same)
  ...  24 more gazetteer entries, all identical
  40   -- EMPTY --                      -- EMPTY --
  41   Sector is out of range of current fuel supply      (same)
```

**Slots 12, 13, 15 and 40 are empty in both copies, and slot 14 is a header
with nothing behind it.** Two of two. The rest of the table is a complete
in-fiction gazetteer — thirty entries from `The Plexus` and `Kal Khoum Galaxy`
to `Wheel world` and `Jud-Fornos`, each with two or three sentences of
description — so these are four places the ship's console has a slot for and
nobody wrote.

Their position says something too: 12, 13 and 15 sit between the
course-plotting message (11) and the first gazetteer entry (16), and 40 sits
between the last one (39) and the out-of-fuel refusal (41). They are the ends
of two runs, which is where an unfinished list stops rather than where a
deliberate gap would be.

## Duplicated slots

The 41-entry dispatch table at unpacked offset 16,674 has **40 distinct
targets**: two of its slots branch to the same handler. And in the hotspot
table quoted in [05-script-engine.md](05-script-engine.md), six of thirteen
clickable regions share one message pair. Neither is a bug; both are what
reuse looks like when a table is the unit of authoring.

## What the disc says about the people

The full credit, from `all.all` record 30 and nowhere else:

```
UNIVERSE
Copyright Core Design 1994
Programmed by Gary Antcliffe
Graphics by Rolf Mohr,
Stuart Atkinson And
Jim Bottomley-Mason
Music by Martin Iveson
```

One programmer, three artists, one musician. `Rolf Mohr` appears a second time
inside the intro's still-packed data, and the intro's own credit text thanks
`CORE Design for laughing at us during the...` and names someone as
`Programmer and creator of S.P.A.C. mode.` — an in-joke crediting a mode the
game does not appear to have.

`D J Pocock`, the name in the PVD's data-preparer field, appears **nowhere
else on the disc**. That is the third Pocock master in a row where the name
leads nowhere and the fourth overall.

## A crash panel of its own

`code.prg` handles the processor's exceptions 2 to 15 itself. It masks the
interrupts, sets up a one-bitplane display and prints, from a string at unpacked
offset 10,330:

```
guru            the exception's number
d0 ... d7   a0 ... a7
access  addr  inst  sr  pc
stack
```

then stops with `STOP #$2700`. The first three lines after the registers are
filled only for bus and address errors, whose frame has them. The text uses a
little font of its own. It is a tool for whoever was debugging a game with no
operating system under it, and it shipped. A disc error is cruder: a red screen,
for ever.

## Things with no way in

* ten verbs with a label and no button ([06-text.md](06-text.md));
* four scenes of 58 ([05-script-engine.md](05-script-engine.md));
* the mouse, and walking to where it clicks (the same page);
* `MUSIC ON /SOUND FX ON` and an empty routine in the main loop
  ([08-audio.md](08-audio.md)).

## What is *not* here

Worth recording as results in their own right:

* **no empty directories** (two earlier discs have three between them);
* **no `.info` files** — so the shared-icon check that identified Blitz Basic 2
  on two other discs has no answer here;
* **no symbol table** in either program — nothing was left unstripped;
* **no debug strings** beyond the crash panel above, no assertion text, no
  "internal hardware error" of the kind Microcosm shipped 195 copies of;
* **no `$VER:`** on any game file and no naked build banner;
* **no eighth cruncher** — one codec, used everywhere;
* **no module, no 8SVX, no PCM file** — the audio is entirely Red Book;
* **no high-score table**, so the trick that dated Fire & Ice (a default entry
  of 68000 points under the programmer's initials) has nothing to work on
  here.

Eight negatives on a disc that gave up a program per room, an EEPROM driver and
eighteen missing files. The negatives are cheap and two of them — the missing
`$VER:` and the missing banner — are why the timestamp log in
[02-filesystem.md](02-filesystem.md) is the only thing dating this release.
