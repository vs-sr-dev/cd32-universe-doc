# 4. Compression

One codec, **RNC ProPack method 1**, and three levels of it inside one another.

Reproduce with `python3 tools/census.py _work/iso`,
`python3 tools/packscan.py _work/iso` and
`python3 tools/containers.py _work/iso`. Output in
[notes/pack-scan.txt](../notes/pack-scan.txt) and
[notes/containers.txt](../notes/containers.txt).

## The census first, the magic scan second

The platform checklist's rule — compression ⇔ a floppy ancestor — is at
[8 of 8] and this disc does not test it in the clean direction, because the
evidence for an earlier release is unambiguous and so is the compression.
The earlier-release evidence, from the disc alone:

* the game's own intro text, in Italian, says **`versione di UNIVERSE su P.C.`**
  and **`versione PC di UNIVERSE.`** — the script talks about a PC version of
  itself;
* a complete **floppy save-disk system** is in `all.all`: `Please insert a save
  game disk.`, `This is not a save disk. Press 'Y' to format disk`,
  `Cannot format game disk!`, `Cannot save any more on disk!`, `Please type
  file name and press return.`;
* an **Amiga UK keyboard map** is compiled into `code.prg`, on a console with
  no keyboard;
* `1meg.pak` and `fmem.pak` are named for memory configurations — one megabyte
  and fast memory — which is an A1200/A500 concern and not a CD32 one.

And 47 of 52 files are packed. The rule holds; it is not an independent test.

## The census

| | files | bytes |
|---|---:|---:|
| RNC ProPack method 1 | 47 | 4,339,864 |
| AmigaDOS hunk, unpacked (`loader`, `SetPatch`, `noopenwb`, `FreeAnim`) | 4 | 57,716 |
| plain text (`s/Startup-Sequence`) | 1 | 59 |

Every CRC-16 in every header matches. Nothing on this disc is PowerPacker,
Imploder, CrunchMania, Bytekiller, RNC method 2, RNC under a rotating XOR key,
or anything with no magic at all. **No eighth cruncher.**

Entropy would have found all of it: 44 of the 52 files are above 7.5 bits per
byte read whole, and the top-level streams are large. That is the *sufficient*
condition working, and it is not what found the interesting part.

## The nesting, which entropy cannot see

A magic scan at **every** byte offset, accepting a candidate only when the
decompressor consumes exactly the declared packed length and both CRC-16s
match, finds **342 streams** where the census finds 47:

```
depth 0    62 streams    4,324,396 packed ->  5,664,640 unpacked   1.31x
depth 1   236 streams    2,899,539 packed ->  6,078,872 unpacked   2.10x
depth 2    44 streams      309,870 packed ->    609,936 unpacked   1.97x
          ---
          342 streams, 272 of which have nothing packed inside them
          259 raw gaps between streams, 1,092,381 bytes
```

Depth 2 is **RNC inside RNC inside RNC**. Fire & Ice was the first disc here
to show nesting at all — PowerPacker streams hidden inside already-unpacked
PowerPacker files — and this is one level deeper, in a different codec, with
the CRC to prove every step.

Nothing announces any of it. There is no directory, no stream count and no
length table in front of any container; the structure is recovered by scanning
and validating, which cannot produce a false positive because a byte sequence
that decodes cleanly to its own declared length is packed by construction.

## Three container shapes

**One stream.** `title.np`, `code.prg`, `intro.pak`, `king.pak` and most of the
`*.pak`/`*.spr` files: one RNC header at offset 0, `18 + plen` = the file size
exactly.

**Concatenated streams with raw gaps** — the seven `scene*.dat`. The top-level
census sees only the first stream and reports a file far larger than what it
unpacks:

```
scene37.dat   35,482 bytes on disc
  @      0   RNC1     516 packed ->      732
  @    516   ---      2,660 bytes raw
  @  3,176   RNC1  18,400 packed ->   64,064
  @ 21,576   RNC1  13,906 packed ->   22,756
              3 streams, 32,822 of 35,482 bytes covered (92.5 %)
```

Reading the census alone, `scene37.dat` looks like a 35 KB file that unpacks
to 732 bytes. It is a 35 KB container holding 87,552 bytes of content.

**A stream whose output is a concatenation** — the nineteen `part*.dat`. The
whole file is one RNC stream; its output is a container of further streams,
some of which are themselves containers:

```
part9.dat    288,510 bytes on disc, one stream -> 289,522 bytes
   within that output, 22 further RNC streams at depth 1
   within five of those, 5 more at depth 2
   23 streams and 5 raw regions in one file
```

The raw gaps are not padding. They carry the resource headers (32-bit offset
tables whose first word is the table's own length), the hotspot tables, the
animation data, and **native 68000 code**: they are the room overlays described
in [05-script-engine.md](05-script-engine.md). On `part1.dat` the depth-2 gaps open with a run of 32-bit
offsets — `0000 0000 0000 a12a 0000 acc2 0000 092c` — which is the resource
directory for that block.

## What the layers hold

Walking the tree and classifying the leaves:

| depth | typical content |
|---|---|
| 0 | the file wrapper, or a scene container |
| 1 | pictures (48,064 and 64,064 bytes — see [07](07-graphics.md)), sprite banks, per-block resource tables |
| 2 | **the text**, in four languages, and the room overlays |

The prose is at the bottom. Of the 49 string tables the scan finds, **47 are depth-1 or
depth-2 blobs**; the only two at depth 0 are `all.all` and `icons.all`, the
interface strings and the inventory descriptions. A pipeline that unpacks one
level and greps sees the menus and none of the script.

## Reproducing it

```
python3 tools/packscan.py  _work/iso           # every stream, every level
python3 tools/containers.py _work/iso          # the tree, with the gaps
python3 tools/unpackall.py _work/iso _work/unpacked
```

`unpackall.py` mirrors the nesting on disk: `part1.dat/part1.dat.000000.bin`
is the outer stream's output, `…000000.d/…000000.000002.bin` a depth-1 stream
inside it, and `…gap006478.bin` the raw region between two of them. 342
streams and 121 gap files; the leaves of that tree hold **9,217,125 bytes**.
