# Universe (Core Design, 1994) — Amiga CD32 — overview

*Universe* is a point-and-click graphic adventure. It is the fourteenth disc in
this Amiga CD32 / CDTV documentation series and the **first point-and-click**
in it, which matters more than the genre label suggests: every earlier disc
here treats text as decoration, and this one stores 602,344 bytes of prose in
four languages and runs the game out of a bytecode interpreter.

Everything below is measured from the disc. Where a figure could not be
established it is in [12-open-questions.md](12-open-questions.md) with the
measurement that failed beside it.

## What the disc says about itself

| Field | Value | Where |
|---|---|---|
| Publisher (PVD) | `Core Design` | PVD offset 318 |
| Data preparer (PVD) | `D J Pocock - ISOCD 1.04 by Pantaray, Inc. USA -` | PVD offset 446 |
| Application id (PVD) | **`Iniverse CD32`** — a typo that shipped | PVD offset 574 |
| Volume id | `Universe` | PVD offset 40 |
| Volume created | 1994-09-13 11:48:04 +0 | PVD offset 813 |
| Copyright, in the game | `UNIVERSE` / `Copyright Core Design 1994` | `all.all`, record 30 |
| Credits, in the game | Programmed by **Gary Antcliffe**; graphics by **Rolf Mohr**, **Stuart Atkinson** and **Jim Bottomley-Mason**; music by **Martin Iveson** | `all.all`, record 30 |
| Version | **none anywhere** — no `$VER:` in any game file and no naked build banner | see [06](06-text.md) |
| Cue `CATALOG` | `5020717200529`, a real EAN-13 | cue sheet |

The studio, the publisher and the year are all confirmed twice over — once in
the ISO 9660 descriptor and once in the game's own copyright panel — and they
agree. The version is not confirmed at all: this is the first disc in the set
with neither a `$VER:` string nor a build banner anywhere on it.

## The shape of the disc

```
track 1     MODE1/2048   2,429 sectors declared, 2,509 in the image
tracks 2-24 AUDIO        182,814 sectors, 40:37, 23 distinct tracks
```

98.65 % of the sectors this disc actually uses are Red Book audio. The whole
game — 52 files, code, artwork, four languages of script — is **2,429 sectors,
0.73 % of a 74-minute CD**.

## Highlights

**The fourth `D J Pocock` master leaves 232 sectors, exactly as predicted.**
The correlation between that one PVD field and the trailing zero run is now
four for four against ten discs at 32. Written down before the sector map was
built. [01](01-disc-image.md)

**A bytecode interpreter with sixteen opcodes.** `code.prg` holds a dispatch
table entered with the *complement* of an opcode byte, so the sixteen commands
are `$F0`–`$FF` and every byte below `$F0` is inline data. Each handler reads
its operands through `(a0)+` and advances an explicit program counter held in
`$62e(a5)` by its own instruction length. A second table of 41 entries (40
distinct handlers, one duplicate) sits beside it, and a third dispatch form
walks a list of longwords in which a positive value is a code address and a
negative one is a command index. No disc in this set has had a script VM
before. [05](05-script-engine.md)

**Three levels of RNC ProPack inside one another.** 342 validated packed
streams, every CRC good, at nesting depths 0, 1 and 2 — a file that is one RNC
stream whose output is a concatenation of RNC streams, some of which are
themselves concatenations. Fire & Ice had PowerPacker inside PowerPacker; this
is one level deeper. [04](04-compression.md)

**The Akiko prediction was wrong, and in a new direction.** Three
`lea $B80000,a5` and two `lea $B80030,a2` — a CD-ROM driver *and* a
bit-banged I²C driver for the CD32's serial EEPROM, with `$BFE001` clocking it.
The prediction, written first, was negative on all three columns. The C2P port
`$B80038`/`$B8003C` really is zero for the fourteenth time; the *pointer load*
is not. The previous scan missed it because it looked at two of the eight
address registers. [09](09-hardware.md)

**Six bitplanes with `KILLEHB` clear — an ECS display on a CD32 in 1994.**
`BPLCON0 $6200`, `BPLCON2 $001B`, 32 colour registers all ≤ `$0FFF`, no
`BPLCON3`, no `BPLCON4`, no `DIWHIGH`. The only AGA register the game touches
anywhere is `FMODE`, written once, with zero — the one write that makes AGA
behave like ECS. [07](07-graphics.md)

**Eighteen files the shipped executable names and the disc does not have.**
`block1_1.np` through `block5_4.np` and `capt.np`, in a file-name table that
otherwise matches the volume exactly, and with `block5` listed before `block4`.
[10](10-leftovers.md)

**A complete floppy save-disk system in a CD32 executable**, with
`Please insert a save game disk.`, a disk format prompt, a filename entry
prompt, and — 40 bytes further on — a full **Amiga UK keyboard map**, on a
console with neither a floppy drive nor a keyboard. The save system that
actually runs is the EEPROM one. [10](10-leftovers.md)

**`C/FreeAnim` and `C/noopenwb` are byte-identical to Liberation's, timestamps
included** — and Liberation is the other `D J Pocock` master with a `c/`
directory at all. [02](02-filesystem.md)

**A 40,820-byte loader with 757 bytes of code in it.** The other 40,003 bytes
are a read buffer declared inside the `HUNK_CODE` block rather than as BSS, so
they were pressed onto the disc as zeros. The buffer is 40,002 bytes and the
`Read()` that fills it asks for 131,072. [03](03-boot-chain.md)

## The documents

| | |
|---|---|
| [01-disc-image.md](01-disc-image.md) | tracks, PVD field by field, the `.TM` block, the sector map and the 232 |
| [02-filesystem.md](02-filesystem.md) | 52 files, the timestamp log, directory order, the two shared utilities |
| [03-boot-chain.md](03-boot-chain.md) | boot script, SetPatch, the loader, the memory map, and where the OS dies |
| [04-compression.md](04-compression.md) | RNC ProPack 1, three nesting levels, the container shapes, the census |
| [05-script-engine.md](05-script-engine.md) | the bytecode VM, its opcodes, the other two dispatch forms |
| [06-text.md](06-text.md) | string tables, four languages, CP437, the verb table, the credits |
| [07-graphics.md](07-graphics.md) | the copper list, EHB, the picture format, the Blitter |
| [08-audio.md](08-audio.md) | 23 Red Book tracks, the CD driver, and what Paula is not doing |
| [09-hardware.md](09-hardware.md) | Akiko, the EEPROM, the pad and the keyboard |
| [10-leftovers.md](10-leftovers.md) | cut content, dead code, and what the disc says about the people |
| [11-executables.md](11-executables.md) | `code.prg`'s relocatable format, the export table, `intro.prg` |
| [12-open-questions.md](12-open-questions.md) | what is not resolved, with the measurement beside it |
