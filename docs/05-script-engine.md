# 5. The script engine

> **Corrected 2026-12-27.** Earlier versions of this chapter described a
> sixteen-opcode bytecode VM that ran the game's scripts. The opcode table is
> real, but it belongs to the *text renderer of the information terminals*. The
> 41-entry table is the *animation sequencer*, not an object/verb dispatcher.
> The room logic itself is **native 68000 code**, stored with each room.

The game is scripted at three levels:

1. **native 68000 overlays**, one per room, calling the engine through its
   123-entry vector table. This is where the logic is;
2. a **markup language** inside the text of the information terminals, with
   sixteen control codes, two of which set and clear game flags;
3. an **animation language** of 41 commands, which can also write engine
   variables and call native code.

Reproduce with `python3 tools/overlays.py _work/unpacked` (output in
[notes/overlays.txt](../notes/overlays.txt)) and
`python3 tools/dispatch.py _work/unpacked/code.prg/code.prg.000000.bin` (output
in [notes/dispatch.txt](../notes/dispatch.txt)). Offsets into `code.prg` are
into the **unpacked** image; see [11-executables.md](11-executables.md).

## 1. The room overlays

54 leaf blobs, all in `part*.dat` and `scene*.dat`, contain
`movea.l $55a(a5),a6` followed by `jsr d16(a6)`: a call through the engine's
vector table. From `part10.dat`:

```
000d4  move.w   #$64, d0
000d8  movea.l  $55a(a5), a6        ; the engine's vector table
000dc  jsr      $2a(a6)             ; entry 7: test flag $64
000e0  beq.b    $108
000e2  bsr.w    $1c0
```

Entry 7 tests a bit in the flag array at `$55e(a5)`; entry 2 sets one and
entry 64 clears one.

```
overlays                          54, 170,014 bytes
code found by recursive descent   65,982 bytes, 16,956 instructions, 1,169 rts
engine vector entries called      100 of 123
code.prg, same method             12,259 instructions
```

The descent drops any run that does not end cleanly, so the overlay figure is
conservative. `scene39.dat` scores zero although it does contain code: its
routine ends in a call to entry 31 that is followed directly by data.

**The overlays are assembled for `$78000`.** `code.prg` reads the room header
with `lea $78000,a6` (unpacked offset 4,396), and the pointers agree. Of the
longwords in `$70000`–`$7FFFF` inside the overlays, 1,003 land on the word
after an `rts` in their own blob if the base is `$78000`; the next best base
scores 84.

The header is read in sequence from `$78000`. It opens with offsets into the
room's resources. At `+$30` is a vector-table displacement called on entry, and
at `+$32` a pointer to a list of further calls.

### The call list nobody uses

That list is made of longword pairs, an argument and a function:

```
  move.l  (a4)+, d0            ; the argument; zero ends the list
  beq     done
  move.l  (a4)+, d1            ; the function
  tst.l   d1
  bpl.b   direct
  neg.w   d1
  movea.l $55a(a5), a6         ; negative -> the engine vector table
  jsr     (a6, d1.w)
  bra     next
direct:
  movea.l d1, a0
  jsr     (a0)                 ; positive -> an absolute code address
```

The pointer to it is **null in all 54 overlays**.

## 2. The information-terminal markup

At unpacked offset 40,320 the terminal's text renderer has just read a
character:

```
  move.b  (a0)+, d0            ; the next character
  beq     done
  cmpi.b  #$e1, d0             ; sharp s -> glyph $7f
  ...
  cmpi.b  #$aa, d0
  bcc.w   control              ; $aa and above -> the table below
  cmpi.b  #$0a, d0             ; newline
  cmpi.b  #$20, d0             ; space
```

and `control`, at 40,662, is the table:

```
40662  4d fa 00 12        lea.l   $12(pc), a6      ; a6 = the table, just below
40666  44 00              neg.b   d0               ; code -> index
40668  53 40              subq.w  #1, d0
40670  02 40 00 ff        andi.w  #$ff, d0
40674  e5 40              asl.w   #2, d0           ; four bytes per entry
40676  4e b6 00 00        jsr     (a6, d0.w)
40680  4e 75              rts
40682  60 00 00 3e        bra.w   code_FF
40686  60 00 00 48        bra.w   code_FE
       ... sixteen entries ...
```

The index is `(~code) & $ff`, so the sixteen codes are `$F0`–`$FF`. Nothing
guards the gap: a byte in `$AA`–`$EF` other than `$E1` would jump past the end
of the table. `$62e(a5)` counts the bytes consumed in the current step and is
then added to the position in the string.

| code | bytes | what it does |
|---|---:|---|
| `$FF` c | 2 | text colour: bit *n* of `c` selects set or clear in bitplane *n* |
| `$FE` hh ll | 3 | pause for a 16-bit count |
| `$FD` n | 2 | typing speed: `n + 1` characters per step |
| `$FC` r | 2 | cursor to text row `r` (y = 8r) |
| `$FB` h r | 3 | set the text window: `h` rows from row `r` |
| `$FA` | 1 | clear the window and home the cursor |
| `$F9` | 13 | a clickable link on this line: text offset, callback, argument (three longwords) |
| `$F8` `$F7` `$F6` `$F5` | 1 | select one of four glyph sets (two width tables) |
| `$F4` | 5 | pointer to a table of clickable rectangles, each with a callback |
| `$F3` a b c | 4 | fills a record at `$13D70` and calls `$13CC`; effect not identified |
| `$F2` | 5 | callback to run on the next engine tick (`$7ce(a5)`, `$61c(a5)`) |
| `$F1` hh ll | 3 | **set** a game flag (vector entry 2) |
| `$F0` hh ll | 3 | **clear** a game flag (vector entry 64) |

`$F9`, `$F4` and `$F2` take one more byte when their longwords would start at
an odd address. A page from `part1.dat`:

```
FA           clear
FF 18        colour $18
"TERMINAL POINT LINK TO:" ...
FF 1A        colour $1A
F9 00 000009C4 000780C6 000795E0    link: text $9C4, callback $780C6
"A/1Y"
```

The callback `$780C6` is native code in the same room's overlay.

204 pages open with `FA FF 18`, counting every language. The codes in them:

```
$FF x350  $FE x88  $FD x137  $FA x205  $F9 x391
$F6 x1    $F4 x16  $F3 x8    $F2 x4
```

`$F0` and `$F1` do not occur in those pages. Whether any other text uses them
has not been established.

## 3. The animation sequencer

Each on-screen object points to its animation at `+$2e`:

```
word    ticks per step
word    length of the step list, in bytes
word... steps: a frame number, or a negative word = a command
```

`$2a` in the object is the tick counter and `$2c` the position. A step that is
not negative is stored in the object's first word, as the frame. A negative one
is negated and used as a displacement into 41 `bra.w` entries at unpacked
offset 16,674, so the commands are the multiples of four from `$FFFC` down to
`$FF5C`. Operands follow the command in the list. 40 handlers are distinct;
`$FF98` and `$FF94` share one that does nothing.

| command | what it does |
|---|---|
| `$FFFC` | retire the object |
| `$FFF8` | jump to another animation |
| `$FFF4` / `$FFF0` | wait a fixed / random number of ticks |
| `$FFEC` | writes `$624(a5)` and `$7e2(a5)`; not identified |
| `$FFE8` `$FFE4` `$FFE0` | write an engine variable (long, word, byte) |
| `$FFDC` `$FFD8` `$FFD4` | write a field of the object (long, word, byte) |
| `$FFD0` | **call native code** at an absolute address |
| `$FFCC` `$FFC8` `$FFC4` | add to a field of the object |
| `$FFC0` `$FFBC` `$FFB8` | add to an engine variable |
| `$FFB4` / `$FFB0` | spawn an object, at an absolute position / relative to this one |
| `$FFAC` / `$FFA8` | start one of the object's two movement paths (`$1e`, `$26`) |
| `$FFA4` / `$FFA0` | the same for the engine paths at `$ba(a5)`, `$c2(a5)` |
| `$FF9C` | stop the animation |
| `$FF98` `$FF94` | nothing |
| `$FF90` `$FF8C` `$FF88` | write an absolute address (long, word, byte) |
| `$FF84` / `$FF78` | set the position / move by an offset |
| `$FF80` / `$FF7C` | arm a loop counter / decrement it and loop back |
| `$FF74`–`$FF60` | set or add to `$74e`, `$752`, `$756` in the engine state; not identified |
| `$FF5C` | writes `$96`, `$98` and `$614(a5)`; not identified |

An example from `part10.dat`, at `$785A2`:

```
0004 003c           4 ticks per step, $3c bytes
0092                frame $92
ffd8 0008 ffff      object word 8 = $ffff
fff4 0060           wait $60 ticks
ffd8 0008 0000      object word 8 = 0
ffa8 00000000       clear the path at $26
0093 0093 0094 0094 frames
```

Objects are 62-byte records; vector entry 4 looks for a free one among 32.

## Hotspots

> **Corrected 2026-12-27.** The records are not variable in length, and `ffff`
> is not a terminator: it is a field that is nearly always unused.

A room's clickable regions are fixed 22-byte records, up to a word with its top
bit set:

```
+0   x, y, width, height        four words
+8   description, name          two message ids; the top bit means the room's own table
+12  ffff                       the object to pick up, where there is one
+14  code                       what an object must match to be used here
+16  action                     index into the room's action records, 42 bytes each
+18  flags                      a longword: the verbs that do something here
```

From `part1.dat`, scene 3 (`python3 tools/engine.py _work/unpacked --hotspots`
prints all 472):

```
   x    y    w    h  code act  flags
 232   88   56   72    2   4  08000000  Door
  84   48   30   44    0   1  00000000  Door
 118   60   10   10    0   5  00020000  Termial Console
```

**These records are also the reason a raw Akiko scan misfires on this disc.**
`00 B8 00 38` is the byte pattern of the Akiko chunky-to-planar port and it is
also the byte pattern of a hotspot at x = 184, y = 56. There are seven such
hits on the disc and four for `00 B8 00 3C`, none in code, all in resource
data. See [09-hardware.md](09-hardware.md) for how the real references are
found and where they are.

## What each verb asks for

A verb is a handler in `code.prg`, and each has its own test. A bit of the
hotspot's flag longword must be set; the verbs that take an object also want the
object to carry the same bit, and **its code to equal the hotspot's**.

| verb | flag bit | an object? |
|---|---:|---|
| PUSH/PULL | 16 | |
| USE, on its own | 17 | |
| OPEN/CLOSE | 18 | |
| WEAR | 20 | |
| LOOK, with an effect | 21 | without the bit, it shows the description |
| JUMP | 25 | |
| PICKUP | 24 | |
| INSERT ... into | 26 | bit 26 and the code |
| THROW ... at | 27, and not 24 | bit 27 and the code |
| USE ... with | 30 | bit 30 and the code |
| ATTACK ... with | 31 | bit 31 and the code |
| EAT/DRINK | | bit 19 of the object |
| COMBINE | | a list of six recipes, and nothing else |

So nothing carries over from one verb to another: two objects that COMBINE
cannot be USEd together, and a vehicle that takes JUMP refuses USE. The refusal
is a stock sentence either way.

The six recipes, and the scenes with their music, are in
[notes/engine.txt](../notes/engine.txt).

## Scenes

A table of 58 scenes gives each one a part and an address in it, or a file of
its own. Vector entry 31 goes to scene `d0 - 1`; `$65a(a5)` says by which
entrance.

**Four entries are dead.** No code names scenes 12, 31, 52 or 53. Scene 12
repeats scene 13's address, 31 points two bytes before the end of `part11.dat`,
52 has the accent table where its file name should be, and 53 is empty. Entering
12 or 31 by hand crashes the game. Whether they were rooms once is not on the disc.

## Walking to a click

`code.prg` can walk Boris to where a pointer clicks (address `$580E`): it takes
the point, or a hotspot's own standing place, finds a way there and runs if the
same place is clicked twice. It waits for a flag, `$07(a5)`, that nothing
raises. The routine that did (`$3552`) reads a **mouse in port 1**,
counters and both buttons, and is on the disc with no caller. On the CD32 the
pad walks Boris directly and moves the pointer only while a verb wants a target.

## What is not resolved

Most of the vector table: of 123 entries only a handful have a name here (2, 7
and 64 are the flags, 4 spawns an object, 6 is the random number, 31 changes
scene, 85 plays music). There is no symbol table to anchor the rest. See
[12-open-questions.md](12-open-questions.md), item 4.
