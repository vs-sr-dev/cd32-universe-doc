# 8. Audio

23 Red Book tracks, 40 minutes 37 seconds, and a CD driver the game wrote
itself because there is no operating system left to ask.

Reproduce with `python3 tools/audiotracks.py .`; output in
[notes/audio-tracks.txt](../notes/audio-tracks.txt).

## The tracks

| track | mm:ss | sectors | | track | mm:ss | sectors |
|---:|---:|---:|---|---:|---:|---:|
| 2 | 2:32 | 11,416 | | 14 | 2:34 | 11,576 |
| 3 | 2:26 | 10,968 | | 15 | 0:58 | 4,376 |
| 4 | 2:25 | 10,904 | | 16 | 2:27 | 11,032 |
| 5 | 2:25 | 10,904 | | 17 | **3:05** | 13,880 |
| 6 | 1:32 | 6,904 | | 18 | 2:22 | 10,680 |
| 7 | 1:26 | 6,456 | | 19 | 2:25 | 10,904 |
| 8 | 1:34 | 7,064 | | 20 | 2:35 | 11,640 |
| 9 | 0:31 | 2,360 | | 21 | 0:13 | 984 |
| 10 | 0:19 | 1,432 | | 22 | 0:15 | 1,144 |
| 11 | 2:25 | 10,904 | | 23 | 0:59 | 4,440 |
| 12 | 2:35 | 11,640 | | 24 | **0:11** | 846 |
| 13 | 2:18 | 10,360 | | | | |

**All 23 are distinct by SHA-1** — no duplicated track, which three discs in
this set have shipped. The lengths split cleanly into fourteen pieces of
2:18–3:05 (music) and nine of 0:11–1:34 (stings and short cues), and tracks 4,
5, 11 and 19 are all exactly 10,904 sectors while being four different pieces
of music — a mastering length, not an accident of composition.

`Music by Martin Iveson` is the disc's own credit for all of it.

## Paula is doing almost nothing

Base-register-tracked scan of `code.prg` and `intro.prg`
([notes/registers.txt](../notes/registers.txt)):

```
AUD0LCH..AUD3VOL reached through a $dff000 base:   1 register, AUD1DAT, x2
audio registers written absolutely:                0
```

Two writes to `AUD1DAT` in the whole game and nothing else in the audio
register file — no `AUDxLC`, no `AUDxLEN`, no `AUDxPER`, no `AUDxVOL` reached
through a tracked base. Two `AUD1DAT` writes with no channel set up is the
standard idiom for silencing the output before enabling DMA, not for playing
anything.

A displacement-only scan — one that matches `d16(aN)` where the displacement
falls in `$a0`–`$df` without checking what `aN` holds — reports 34 hits in
`code.prg`. That is the upper bound and it is the wrong number: the same
displacements address the game's own structures through other base registers.
The two figures are reported together deliberately, because the gap between
them is the whole point of tracking the base.

**There is no module, no IFF 8SVX and no raw PCM file anywhere on the disc.**
Every byte of the game's audio is on tracks 2–24.

## How the game reaches the drive

`OpenDevice` is called **zero** times. There is no `cd.device`, no `io_Command`
to a real `IOStdReq`, and no `CD_PLAYTRACK`: the loader kills interrupts and
DMA before the game starts (see [03-boot-chain.md](03-boot-chain.md)), so
there is no Exec left to open a device with.

The game drives **Akiko** instead. `code.prg` contains two
`lea $00B80000,a5` sites and `intro.prg` one, and the register offsets reached
through that base are the CD-ROM interface:

```
$B80004  x4    status
$B80008  x1    status / interrupt word
$B80010  x1    command
$B80014  x1    command
$B80018..$B8001F  x15   the command and subcode block
$B80020  x2
$B80024  x2
```

The service routine reads `move.l $8(a5),d2 / and.l $4(a5),d2` and tests bits
26, 27, 28 and 31 of the result, then reads CIA-B's interrupt control register
at `$BFED01` — an interrupt handler for the drive, hand-written, running with
the OS switched off.

## The TOC question

**The game does not read the disc's table of contents**, and it does not name
tracks as constants in an `io_Offset` either, because there is no `io_Offset`.
What it does instead is not established from this disc: the track number
reaches the drive through the Akiko command block at `$B80018`, built by code
that is entered from the engine's vector table, and no literal track number
survives as a recognisable immediate in either program.

So the third case in this set's TOC column is neither Guardian's (reads the
TOC and filters on the `CONTROL` bits, two tracks reachable of twelve) nor
Banshee's and Fire & Ice's (never reads it, names tracks as constants). It is
**a third answer: reaches the hardware directly and builds the command by
hand**. How many of the 23 tracks the game can actually reach is open — see
[12-open-questions.md](12-open-questions.md) item 4.

What the disc does say, in `all.all` slot 26, is that the player chooses:

```
MUSIC ON /SOUND FX ON
```

one label with a slash in it, toggling two things — which, given that Paula is
idle, means both of them are Red Book.
