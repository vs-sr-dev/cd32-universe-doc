# 1. The disc image

Reproduce with `python3 tools/isodump.py "<track 1>.iso"` and
`python3 tools/audiotracks.py .`; the raw output is in
[notes/iso-volume.txt](../notes/iso-volume.txt) and
[notes/audio-tracks.txt](../notes/audio-tracks.txt).

## Tracks

```
CATALOG 5020717200529
TRACK 01  MODE1/2048   5,138,432 bytes = 2,509 sectors
TRACK 02  AUDIO        (PREGAP 00:02:00)
...
TRACK 24  AUDIO
```

The catalogue number is a real UK EAN-13, not the thirteen zeros four discs in
this set carry.

| | sectors | share of a 333,000-sector CD | share of what is used |
|---|---:|---:|---:|
| data track, declared | 2,429 | 0.73 % | 1.35 % |
| Red Book, 23 tracks | 182,814 | 54.9 % | **98.65 %** |
| used | 185,323 | 55.7 % | |

40 minutes 37 seconds of music against a game that fits in five megabytes. All
23 audio tracks are distinct by SHA-1 — no disc in this set has shipped more
Red Book tracks and none has had a higher audio-to-data ratio.

## The primary volume descriptor

Written twice, at 16 and 17, byte for byte identical, with the terminator at
18 — the one habit that survives every mastering tool in this set.

| Offset | Field | Value |
|---:|---|---|
| 8 | system identifier | `CDTV` + 28 **spaces** |
| 40 | volume identifier | `Universe`, NUL-padded |
| 80 | volume space size | **2,429** sectors (LE and BE agree) |
| 128 | logical block size | 2,048 |
| 132 | path table size | 30 |
| 140 / 144 | L path table / optional | **20 / 20** |
| 148 / 152 | M path table / optional | **19 / 19** |
| 156 | root directory | LBA 22, 4,096 bytes, dated **1978-01-01 00:00:00** |
| 190 | volume set identifier | empty |
| 318 | publisher | `Core Design`, NUL-padded |
| 446 | data preparer | `D J Pocock - ISOCD 1.04 by Pantaray, Inc. USA -` |
| 574 | application identifier | **`Iniverse CD32`** |
| 813 | creation date | 1994-09-13 11:48:04 +0 |
| 830/847/864 | modification / expiry / effective | all NUL |
| 881 | file structure version | 1 |

Every ISOCD 1.04 habit this document has collected is present: the duplicate
descriptor, the optional path-table pointers filled with the mandatory ones,
NUL padding on every field it was given a value for, the system identifier
space-padded as a constant, mixed-case file names, path tables before the
files, and an image longer than the declared volume.

### `Iniverse CD32`

The application identifier is the title with its first letter wrong. `U` and
`I` are adjacent on a QWERTY keyboard, so this is a one-key slip in a
free-text box that nothing on either console reads. It is the fifth kind of
answer this set has seen in that field — title, genre, medium, title-plus-
console, empty — and the first that is simply a typo.

The rest of the boxes are filled in the "title and console" convention that
Banshee, Liberation and HeroQuest II also use, so three of the four free-text
fields carry real information here and the fourth carries a mistake.

## The `.TM` block

The pointer is in the application-use area and has ISOCD's usual shape:

```
offset 884:  46 53 00 00        "FS"
offset 888:  54 4D 00 14        "TM", 0x0014 = 20   <- the fixed constant
offset 892:  00 00 08 00        0x0800 = 2,048      <- length
offset 896:  00 00 00 15        21                  <- LBA
```

At LBA 21, 2,048 bytes: the Commodore trademark banner in ASCII art, then at
`0x44C` the unlinked `exec` object file with its `HUNK_SYMBOL` block intact —
`_intena`, `_LVOWait`, `NewList`, `AddPort`, `pm_call`, `REMHEAD.033`,
`ENABLE.031/032/034` and the rest.

```
SHA-1  c5ffcef2a5e33d2df606185823cd95d1c174d65f   whole sector, 2,048 bytes
SHA-1  8d84115154d70360b3469acc99cdad3db0ed2c92   banner, 0x000..0x44C
SHA-1  690aae24a96b69659066e691d0b07db301260572   object file, 0x44C..0x7B8
```

All three match the eleven CD32-era discs that came before. **Twelve discs,
the same 2,048 bytes**, in a sector nothing reads, against one disc (Speris)
that carries the CDTV driver instead. No `.TM` file in the root.

## The sector map

```
16-17   primary volume descriptor, written twice
18      descriptor set terminator
19      M path table
20      L path table
21      the .TM block
22-23   root directory, 4,096 bytes
24      /s
25      /s/Startup-Sequence          <- first file
26      /C
27      /C/SetPatch
...
2175    /title.np                    <- last file, 44,855 bytes, ends at 2197
2197-2428  UNCLAIMED, 232 sectors, all zero
----    declared volume ends at 2,429
2429-2508  image overrun, 80 sectors, all zero
```

**One unclaimed run in the whole volume, and it is 232 sectors.** No front
gap: the file system starts at LBA 24, four sectors after the root directory,
with no space wasted anywhere before the last file. That is the same shape as
Banshee and Fire & Ice, and it is the fourth negative for the
"front gap as a seek optimisation for Red Book during play" reading — this is
the disc in the set with the *most* Red Book by track count, it plays music
throughout, and it has no gap at all.

### The 232, and the prediction that was written first

The platform checklist carries a correlation between the PVD's data-preparer
field and this run: the only three discs of thirteen that leave 232 zero
sectors rather than 32 were the only three whose preparer field read
`D J Pocock`. The prediction recorded before this disc's sector map was built
was **232 if the field says Pocock, 32 if it names anyone else**.

The field says Pocock. The run is 232.

```
disc         preparer      declared volume   trailing zero run
Liberation   D J Pocock            82,502    232
Banshee      D J Pocock             1,687    232
Fire & Ice   D J Pocock             1,270    232
Universe     D J Pocock             2,429    232
the other 10 various            772..255,552  32
```

Four discs, four studios, four publishers, one name, and a 34:1 range of
volume sizes inside the Pocock group. On this disc the run is **9.6 % of the
declared volume**. The correlation is not in question any more; the mechanism
still is.

### What this disc adds to the mechanism hunt

Already excluded by earlier discs: volume size, ISOCD version, image overrun,
presence of audio tracks, studio, publisher, field padding, the duplicate PVD,
the `.TM` block. This disc adds four more measurements and one lead.

**Image overrun: 80 sectors** (2,509 in the image, 2,429 declared). The four
Pocock discs now read 103, 86, 87, 80 against 106, 150, 152, 152, 152, 180,
225, 227 and 0 on the rest. The Pocock values cluster in the low 80s–100s but
Dragonstone's 106 sits inside that range, so the separation is not clean and
this is not the mechanism.

**Directory record order.** Strict ISO 9660 ASCII order, with three
inversions against LBA order — `C`, `loader` and `s` are physically ahead of
where the sorted directory would put them. The LBA layout is: the two
directories and their contents (24–35), then `loader` (37), `code.prg` (57),
`copper.prg` (76), then every remaining file in strict alphabetical order from
`1meg.pak` at 77 to `title.np` at 2175. Three files are hoisted ahead of the
alphabetical run and one of them is the file the boot script names.

**`;1` version suffixes** are present on every file record and absent from the
two directory records, which is ordinary.

**The lead, and it is a file rather than a field.** `C/FreeAnim` and
`C/noopenwb` on this disc are byte-identical to `c/FreeAnim` and `c/noopenwb`
on Liberation, **with the same timestamps to the second** — and Liberation is
the other Pocock master that has a `c/` directory at all. Two of the four
Pocock discs therefore shipped the same two utility binaries out of the same
directory; Banshee and Fire & Ice ship neither and open `freeanim.library`
from CD32 ROM instead. That is a shared build kit between two discs, not a
property of all four, so it does not explain the 232 either — but it is the
first thing found that links two Pocock masters and no other disc, and it is
worth carrying to the fifth. See [02](02-filesystem.md).

`232 − 32 = 200` sectors `= 409,600 bytes` still matches nothing on this disc:
not a file, not a plane, not a buffer, not a track length.
