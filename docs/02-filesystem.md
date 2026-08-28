# 2. The file system

52 files in three directories. Full listing with sizes, dates and SHA-1s in
[notes/file-inventory.md](../notes/file-inventory.md); the timestamp log in
[notes/timestamps.txt](../notes/timestamps.txt).

```
/                       LBA   22   4,096 bytes
/C                      LBA   26   2,048 bytes    3 files
/s                      LBA   24   2,048 bytes    1 file
```

**No empty directories.** Two discs in this set have shipped one (Banshee's
`/icons`, Fire & Ice's `/Initial` and `/Misc`), always among the last records
written; this disc has none, and the observation still costs nothing to make.

**No `.info` files at all.** Nothing on this disc is meant to be launched from
Workbench: there is no icon, no `DefaultTool`, no `IconX` script. Every disc in
this set that has an `.info` file has it because the title can also be run from
a desktop; this one cannot. The shared-`.info` check that identified Blitz
Basic 2 on two other discs therefore has no answer here, and that absence is
the result.

## What is on it

| group | files | bytes on disc |
|---|---:|---:|
| `part1.dat` … `part19.dat` | 19 | 3,167,207 |
| `scene10/11/37/38/39/51/56.dat` | 7 | 369,882 |
| pictures and banks (`*.pak`, `*.spr`, `*.all`, `*.np`, `book/intro/king/menu.dat`) | 18 | 734,355 |
| programs (`loader`, `code.prg`, `intro.prg`, `copper.prg`) | 4 | 109,240 |
| `C/` utilities | 3 | 16,896 |
| `s/Startup-Sequence` | 1 | 59 |

The scene numbering is not contiguous — 10, 11, 37, 38, 39, 51, 56 — and that
is not a sign of missing files: `code.prg`'s file-name table names exactly
those seven and no others, so the gaps are scenes that live inside the `part`
files rather than as separate resources. The eighteen files the table names
and the disc does *not* have are a different matter entirely — see
[10-leftovers.md](10-leftovers.md).

## The two shared utilities

```
3,492 bytes  1993-05-19 12:06:29  /C/FreeAnim  449c610071ace58d8c7877aafd114588b8aa7074
  204 bytes  1993-11-03 11:22:26  /C/noopenwb  e0538ef1edf0e26677bb5f042158e643a337c41e
```

Both hashes, and both timestamps to the second, are identical to
**Liberation**'s `/c/FreeAnim` and `/c/noopenwb`. `FreeAnim` is additionally
identical to **Gloom**'s `/freeanim`, which that disc dates 1995-06-28 — so
the binary circulated with its date preserved in one case and re-stamped in
another.

`FreeAnim` is a SAS/C program (`main.c`, `ver6.00`, template
`/auto/close/wait`, console `con:10/10/320/80/`) that opens `dos.library` and
`freeanim.library`, with `intuition.library` and a `*** Break:` handler for the
console version it was compiled from. `noopenwb` is 204 bytes, one CODE hunk,
one relocation, and carries a real version string:

```
$VER: noopenwb 37.1 (3.11.93)
```

That is the only `$VER:` on the disc besides SetPatch's, and neither belongs to
the game.

**What makes this worth a section.** The link is between the two `D J Pocock`
masters that have a `c/` directory at all: Liberation (Byte Engineers /
Mindscape) and Universe (Core Design). The other two Pocock discs, Banshee and
Fire & Ice, ship no wrapper command and open `freeanim.library` from CD32 ROM.
So this is a shared build kit across two unrelated studios rather than a
property of the Pocock group — but it is the only concrete artefact found so
far that two Pocock discs share and the ten others do not, and it is a file
rather than a field. See [01](01-disc-image.md) and open item 3.

## The timestamps

Five distinct writing sessions and one of the cleanest logs in this set. No
1978 group, no 1980 group, no wrong clock, nothing to subtract.

```
1993-05-19 12:06:29   /C/FreeAnim          inherited with the binary
1993-11-03 11:22:26   /C/noopenwb          inherited with the binary
1993-11-11 09:50:58   /C/SetPatch          a month after the 40.14 release
                                           (7.10.93) it declares

1994-08-26 11:29:18   /logo.pak       ]
      ...      ...    44 files        ]   9 minutes 36 seconds
1994-08-26 11:38:54   /scene56.dat    ]

1994-08-26 14:02:54   /C  directory record
1994-08-26 14:04:05   /s  directory record and /s/Startup-Sequence
1994-08-26 18:59:56   /loader

1994-08-31 09:39:38   /part11.dat          one file, alone

1994-09-02 13:56:46   /part1.dat      ]
1994-09-02 13:56:56   /part2.dat      ]   26 seconds
1994-09-02 13:57:00   /part6.dat      ]
1994-09-02 13:57:12   /part12.dat     ]

1994-09-13 09:30:14   /code.prg       ]   5 seconds
1994-09-13 09:30:19   /intro.prg      ]

1994-09-13 11:48:04   PVD volume creation
```

Read as a work log this is unusually legible. The whole content set is built
in one nine-and-a-half-minute pass on 26 August; the boot script and the
loader are written that afternoon and evening, three and eight hours later;
`part11` is rebuilt alone five days on; four more `part` files are rebuilt in
26 seconds on 2 September; and the two programs are rebuilt together on the
morning the master is cut, **two hours seventeen minutes** before the
descriptor is written.

The interior of the 26 August pass is not in name order, size order or LBA
order, but it slows exactly where the large `part` files are: four gaps of a
minute or more (11:31:47→11:32:52, 11:33:03→11:34:27, 11:35:06→11:36:26,
11:37:05→11:38:14) each land immediately before a 217–288 KB file. The tool
was packing as it went.

The **root directory record is dated 1978-01-01 00:00:00**, ISOCD's
placeholder, exactly as on the other thirteen. That is the only date on the
disc that is not real.

## Directory order

The records are in strict ISO 9660 ASCII order, so `part10.dat` … `part19.dat`
sort before `part2.dat`. Three records are out of LBA order against that
sort — `C`, `loader` and `s` — because the physical layout is not the
directory order:

```
24..35    /s, /s/Startup-Sequence, /C and the three C/ files
37        /loader          <- the file the boot script runs
57        /code.prg
76        /copper.prg
77..2197  everything else, in strict alphabetical order
```

Three files hoisted ahead of an otherwise alphabetical run, and the first of
them is the one the machine needs first. `intro.prg` — which is what the
loader actually reads — is *not* hoisted; it sits at 338 where the alphabet
puts it. So the hoist is real and its rule is not "load order".
