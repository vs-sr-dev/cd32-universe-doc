# 3. The boot chain

Four lines of AmigaDOS, three utilities, one 757-byte loader, and then the
operating system is switched off and never comes back.

## `s/Startup-Sequence` — 59 bytes

```
c:setpatch quiet
c:noopenwb >nil:
c:freeanim >nil:
loader
```

Lower-case `c:` against an upper-case `/C` directory — AmigaDOS does not care.
No `Assign`, no `Version`, no failat, no path, no volume name anywhere: the
script names `loader` with no path at all, so it depends on the current
directory being the disc root and on nothing else. **The volume identifier
`Universe` is used nowhere on the disc** — not in the boot script, not in an
`.info` file, not in any executable's string table. Rename the volume and this
disc still boots, which puts it with Microcosm rather than with Fire & Ice.

## `C/SetPatch`

```
13,200 bytes   $VER: setpatch 40.14 (7.10.93)
SHA-1  00d74a35300f7009ed02bc47db88427e9e0fc0a5
```

The prediction written before the disc was opened — "if this is a third Core
Design disc, expect 40.14 (7.10.93), SHA-1 `00d74a35…`, 13,200 bytes" — is
correct in every particular. But the reading of that has already been settled
by Fire & Ice, which is Graftgold/Renegade and carries the same binary: this
confirms the **Kickstart release on the build machine**, not the label. A
*different* hash at the same version would still be the finding, and there
isn't one.

## `C/noopenwb` and `C/FreeAnim`

Both byte-identical to Liberation's, timestamps included — see
[02-filesystem.md](02-filesystem.md). `noopenwb` stops the Workbench screen
opening; `FreeAnim` opens and closes `freeanim.library` so the CD32 ROM
resident that owns the CD audio hardware releases it.

## `loader` — 40,820 bytes, of which 757 are code

```
hunk 0  CODE  40,760 bytes
2 relocations, both hunk 0 -> hunk 0, both on the constant $2f6
last non-zero byte at offset 757 of the hunk (1.9 %)
```

The remaining **40,003 bytes are zero**, and the two relocations say why: the
constant `$2f6` — hunk offset 758, the first byte after the code — is a
pointer that `LoadSeg` fixes up, so those zeros are a **40,002-byte read
buffer declared inside `HUNK_CODE` instead of as a BSS hunk**. An assembler
`ds.b` in the wrong section, pressed onto the disc.

It is 0.8 % of the whole data track, and it is not free: it is the largest
single block of nothing in the volume outside the 232-sector run.

The code, in full:

```
  lea   $2f0(pc),a5              ; a5 = a 12-byte scratch block
  moveq #0,d0
  lea   $2fc(pc),a1              ; "dos.library"
  movea.l $4.w,a6
  jsr   -552(a6)                 ; OpenLibrary
  move.l d0,(a5)
  beq   fail
  lea   $308(pc),a0              ; "cd0:intro.prg"
  move.l #$2f6,d0                ; <- relocated: the read buffer
  bsr   load                     ;    Open / Read / Close
  movea.l $4.w,a6
  jsr   -150(a6)                 ; SuperState
  move.w #$2700,sr               ; all interrupt levels masked
  move.w #$7fff,$dff09a.l        ; INTENA  = clear everything
  move.w #$7fff,$dff096.l        ; DMACON  = clear everything
  lea   $300.l,a0                ; absolute $300 -- NOT relocated
  clr.l  0(a0)
  move.l #$200000,4(a0)          ; top of memory
  move.l #$80400,$20(a0)
  clr.w  $24(a0)
  lea   $2f6.l,a0                ; <- relocated: the packed image
  lea   $70000.l,a1
  bsr   decrunch                 ; RNC ProPack 1, in 524 bytes
  move.l #$80400,d0
  moveq #0,d1
  jmp   $70000.l
```

Four things in that are worth naming.

**The loader carries its own RNC ProPack 1 decompressor**, 524 bytes,
recognisable at `cmp.l #$524e4301` — `'RNC'` and method 1. It is the only
decompressor the disc needs before the OS dies. The 758 bytes in front of the
buffer divide cleanly:

```
hunk 0..195     the boot code above                       196 bytes
hunk 196..719   the RNC ProPack 1 decruncher              524 bytes
hunk 720..731   a 12-byte scratch block (a5)               12 bytes
hunk 732..757   "dos.library", "cd0:intro.prg"             26 bytes
hunk 758..40759 the read buffer, all zero              40,002 bytes
```

**It reads with `Read(fh, buf, $20000)` into a 40,002-byte buffer.** 131,072
requested against 40,002 available. `intro.prg` is 29,996 bytes so it fits, and
the file has to stay under 40,002 bytes forever or the loader writes past the
end of its own hunk. That is a latent bug that shipped and never fired.

**`lea $300.l,a0` is not covered by a relocation**, and the relocation table
proves it: only two entries, both on `$2f6`. So `$300` is the literal address
`$00000300` in low memory — inside the space the exception vectors and the
Exec low-memory area occupy on a running Amiga, which is safe only because
this instruction executes after `move.w #$2700,sr` has stopped anything else
from running. This is exactly the case the platform checklist's step 25 is
about: the same four-digit constant read as a file offset, a hunk offset or an
absolute address gives three different answers, and only the relocation table
decides which.

**`SuperState`, then `INTENA` and `DMACON` cleared, and no `UserState` after.**
`move.w #$2700,sr` is privileged and it executes, which is the disc's own proof
that `jsr -150(a6)` is `SuperState` and not `UserState`.

## Where the operating system ends

After that `jmp $70000.l` there is no operating system left. The measurement:

```
jsr d16(a6) with a negative displacement   code.prg   0
                                           intro.prg  0
OpenDevice                                            0
OpenLibrary                                           0 (after the loader)
```

Both game programs contain **zero library or device calls**. Every `jsr d(a6)`
in `code.prg` has a *positive* displacement — 12, 186, 384 and 510 — and each
of those is an index into `code.prg`'s own 123-entry jump table (12/6 = 2,
186/6 = 31, 384/6 = 64, 510/6 = 85). See [11-executables.md](11-executables.md).

`OpenDevice = 0` settles the audio section before it starts: with no device
opened, every `io_Command` byte pattern anywhere on the disc is a false
positive by construction. The game reaches the CD drive by driving Akiko
directly instead — see [08-audio.md](08-audio.md) and
[09-hardware.md](09-hardware.md).

## The memory map, as the code states it

| Address | What | Evidence |
|---|---|---|
| `$000300` | 0x28-byte control block | `loader`, absolute, unrelocated |
| `$007000`–`$013D00` | six bitplanes, 8,800 bytes each | `copper.prg`, `BPL1PT`…`BPL6PT` spaced `$2260` |
| `$003754` | the dummy sprite all eight sprite pointers share | `copper.prg` |
| `$070000` | `intro.prg`, decrunched and entered | `loader` |
| `$078000` | the current room's overlay: header, tables and native code | `code.prg`, `lea $78000,a6`; see [05](05-script-engine.md) |
| `$080400` | passed to `intro.prg` in `d0`; also stored at `$320` | `loader` |
| `$180000` | a second control block of the same shape | `intro.prg`, first instruction `lea $180000,a6` |
| `$200000` | top of memory | `loader`, `move.l #$200000,4(a0)` |

`$200000` is 2 MB, which is exactly the CD32's chip RAM. The game assumes it
and nothing on the disc probes for more.

The resource files carry **absolute pointers into this map**: values like
`$00078FFC` and `$0007901A` appear inside `part4.dat`'s unpacked data. They
point into the room overlay itself, which is loaded at `$78000`; these two are
data records in the same blob. The range also falls inside the `intro.prg`
image (`$70000`–`$79302`), which an earlier version of this page took for the
target. Pointers like these are only possible
because every address
in the system is fixed at build time, which is what taking the machine over
buys.
