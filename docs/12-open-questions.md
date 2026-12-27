# 12. Open questions

Everything here is unresolved, with the measurement that failed beside it. A
question with a number attached is worth more than an answer without one.

---

### 1. What the 232-sector trailing run actually is

Four `D J Pocock` masters, four runs of 232 zero sectors, ten other discs at
32. The correlation is beyond doubt; the mechanism is not.

Measured on this disc and ruled out: declared volume size (2,429 — the group
now spans 1,270 to 82,502), ISOCD version (1.04, same as eleven others), image
overrun (**80 sectors**, against 103/86/87 in the group and 106/150/152/180/
225/227/0 outside it — Dragonstone's 106 sits inside the Pocock range, so the
separation is not clean), audio track count (23, against 10/2/22 in the group
and 0–28 outside), `.TM` block (identical to eleven discs), duplicate PVD
(present everywhere), field padding (identical), publisher and studio (all
four different).

New and also negative: **directory record order** (strict ISO 9660 ASCII on
this disc, three inversions against LBA order), `;1` version suffixes
(present, ordinary), root directory extent (4,096 bytes, two sectors).

`232 − 32 = 200 sectors = 409,600 bytes` matches nothing on this disc either.

**The one new lead is a file, not a field.** `C/FreeAnim` and `C/noopenwb` here
are byte-identical to Liberation's, timestamps to the second included — and
Liberation is the other Pocock master with a `c/` at all. Banshee and Fire &
Ice have neither file. So two of four Pocock discs shipped the same build kit;
that is not a property of the group, but it is the first artefact linking two
of them and nothing else. **On the fifth Pocock disc, hash the `c/` directory
before anything else.**

### 2. Which release the eighteen `.np` files belong to

`code.prg` names `block1_1.np` … `block5_4.np` and `capt.np` — 18 of the 56
game-file names in its table — and none is on the disc. Whether they were cut
from this release, belong to the A1200 floppy release, or belong to the PC
release the intro script mentions is not decidable here: there is no index, no
count, no presence flag and no other reference to any of them.

The measurement that would settle it is a floppy release to diff against. If
one turns up, do the media-level comparison the checklist's step 15 describes,
not just a file list.

### 3. How many of the 23 Red Book tracks the game can reach

The disc never reads its own table of contents and never names a track as an
immediate. The track number reaches the drive through Akiko's command block at
`$B80018`, built by code entered from the engine's 123-entry vector table, and
no literal survives as a recognisable constant in either program. The room
overlays, which call that table, have not been searched for track numbers.

So this is the third answer in the set's TOC column — not Guardian's (reads the
TOC, filters on `CONTROL`, 2 of 12 reachable) and not Banshee's or Fire &
Ice's (never reads it, tracks as constants) — and the reachable count is
unknown. 23 tracks, 40:37, all distinct by SHA-1, and no upper bound
established below 23.

### 4. What the 123 engine entries do

This item used to ask for the grammar of a bytecode. There is none: the room
logic is native code, and the two small languages beside it are mapped in
[05-script-engine.md](05-script-engine.md).

What is missing is the meaning of the engine's vector table. The overlays call
100 of the 123 entries and only a handful are named: 2, 64 and 7 set, clear and
test a flag, and 4 spawns an object. Also unidentified: terminal code `$F3`,
animation commands `$FFEC`, `$FF74`–`$FF60` and `$FF5C`, and whether any text
uses the flag codes `$F0` and `$F1`.

### 5. The palette of the in-game backgrounds, and `title.np`

The 48,064-byte pictures render correctly from the 32-entry 12-bit palette in
their own last 64 bytes — `king.pak` and `intro.pak` both come out clean. The
64,064-byte in-game backgrounds do **not**: the six bitplanes are unambiguous
(rendered one at a time as monochrome they are a coherent landscape) but the
colours come out over-saturated.

The likeliest reason is the **two 3,200-instruction reserved copper regions**
in `copper.prg` — 16 writes per scanline for 200 lines, which would make a
stored 32-entry table only the base state of a per-line palette. That is an
inference from the slot arithmetic, not a measurement: no code was found
writing into those slots, and finding it means following the engine's vector
table into the display routines.

`title.np` is a third format — 68,810 bytes, neither picture size, opening
`005c 0028 0050 1380 0000 0000 4231 0040` — and is not decoded.

### 6. What the four-byte speech record header means

`ff ff 14 08`, `0c 09 14 08`, `02 06 22 58`. The first two bytes select the
speaker or the balloon anchor (`0c09`/`0c08` belong to the droid IQB3 in the
`part9.dat` conversation, `ffff` to everyone else). The last two scale with
the length of the line — `08` on a two-line balloon, `$58` on a sixteen-line
one — but no clean formula fits: at width `$14` a 33-character line gives `08`
and at width `$18` a 182-character line gives `$28`, which is neither
`(lines−1)×8` nor `lines×8` consistently. Sampled on 12 records; the residual
is word wrap, and reproducing it needs the font metrics.

### 7. The `STRP` container in `book.dat`

`book.dat` unpacks to 323,074 bytes holding five `STRP` chunks — at offsets 0,
97,748, 107,850, 119,542 and 285,738 — each followed by a 16-bit count
(`$22`, `$19`, `$1C`, `$1C`, `$2D` = 34, 25, 28, 28, 45). `intro.prg` compares
against the literal `'STRP'`, so the tag is checked at run time. What the
counts count, and what the chunks hold, is not established.

### 8. Whether `part11.dat` was rebuilt for a reason

`part11.dat` is the only file with the timestamp 1994-08-31 09:39:38 — five
days after the main build and two days before the next batch, alone. Nothing
in the file distinguishes it: it packs like the others, holds text like the
others and is the eleventh of nineteen. The observation is free and the
explanation is not on the disc.

### 9. The three hoisted files

The LBA layout is strictly alphabetical from `1meg.pak` at 77 onward, with
`loader` (37), `code.prg` (57) and `copper.prg` (76) placed ahead of it.
`loader` being first is explicable — the boot script names it — but
`intro.prg`, which is what the loader actually reads, sits at 338 where the
alphabet puts it. So the rule is not "load order" and it is not
"boot path". Three files, one rule, unknown.

### 10. Why `$0x96` appears twice in the French intro and once in every other language

Every control byte in the four intro blobs matches across languages except
one: `0x96` occurs 1, **2**, 1, 1 times in English, French, German, Italian,
and `0x80` occurs 14, **15**, 14, 14. Both extra occurrences are in French.
Either the French text carries one more of something the other three do not,
or `0x96` is `û` and `0x80` is `Ç` in those two positions and the
control-byte reading is wrong for them. Two bytes in 41 KB; recorded because
the other eight control bytes match exactly and these two do not.

---

## Predictions recorded before the measurement, and how they came out

| prediction | outcome |
|---|---|
| preparer `D J Pocock` → trailing run **232** | **correct** |
| third Core Design disc → SetPatch 40.14, SHA-1 `00d74a35…`, 13,200 bytes | **correct** |
| third Core Design disc → cruncher RNC ProPack 1 | **correct** |
| Akiko `$B80000` pointer load → negative | **wrong** — 3 sites, and the scan that would have found them was looking at 2 of 8 address registers |
| Akiko `$B80038`/`$B8003C` → negative | correct, 0 of 14 |
| Akiko `$C0DE0000` → negative | correct, 0 of 14 |
| compression ⇔ floppy ancestor | holds, but not an independent test — the ancestor evidence is overwhelming and so is the compression |
| a script interpreter exists | **mostly no** — first recorded as found; the 16 opcodes are terminal text markup and the room logic is native 68000 |
| a still-image codec behind the backgrounds | **no** — pictures are raw planar at two fixed sizes |
| an eighth cruncher | **no** — one codec, RNC ProPack 1, everywhere |
| nesting, after Fire & Ice | **found, one level deeper** — RNC inside RNC inside RNC |
| a chunky path, this being the best remaining candidate | **no** — planar in, planar out, the seventh case |
