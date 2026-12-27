# 6. Text

This is the first disc in this set where the text *is* the game. The prose
census, over the 393 fully unpacked leaf blobs:

```
lang strings      bytes   share   unique uniq bytes
en      1229     130704   21.7%     1192     126031
fr      1514     152054   25.2%     1492     150479
de      1401     148560   24.7%     1385     147117
it      1315     134768   22.4%     1283     131890
?       1185      36258    6.0%     1074      33340
all     6644     602344
```

**602,344 bytes of prose in 6,644 strings, 6.53 % of the 9,217,125-byte
resident image and 13.7 % of the 4,397,639 bytes on disc.** Reproduce with
`python3 tools/textscan.py _work/unpacked`; the full dump is in
[notes/text-dump.txt](../notes/text-dump.txt) and the census in
[notes/language-census.txt](../notes/language-census.txt).

For scale against the rest of the set: two earlier discs ship four languages
(Marvin's Marvellous Adventure, and Banshee with Danish in place of Italian)
and six ship one, in several cases "about forty lines of it". What is new here
is not the language count but the volume — 602 KB of script against a 4.19 MB
disc — and the share ratios, which are what four real translations of one
script look like: French and German long, English short, Italian between.

**No language is short-changed and nothing is untranslated.** On the 87 prose
records where the four language blocks could be aligned position for position,
**zero** strings are byte-identical across all four. HeroQuest II left 19
strings in English, 18 of them the whole ending; this disc leaves none that
the alignment can find.

## The string table format, and the three things that break a naive parser

A table is a run of 32-bit big-endian offsets at the head of a blob. Nothing
declares its length, its record count or its presence.

**The table ends where it ends.** There is no count. The run stops at the
first entry that does not point at a plausible record, and the table can never
be longer than `min(offsets) / 4` because the first record follows it.

**Entries repeat and point backwards.** The writers reuse a line rather than
storing it twice, so a record's extent comes from its NUL terminator and
*never* from the next offset. A parser that computes lengths as
`offs[i+1] - offs[i]` produces garbage on about a fifth of the tables and
rejects the rest as non-monotonic.

**There are two record shapes and only the first byte distinguishes them.**

```
ff ff 14 08  "One of many monitors."  00      <- 4-byte header, then text
ff ff 18 08  "Yet another console."   00
             "Monitor"                00      <- no header at all
             "Console"                00
             "Planet"                 00
0e 0a 0a 08  "Sometime later..."      00      <- header again
```

A speech record carries a four-byte header; a plain name or description has
none and the text begins at the offset. The first byte of a header is never
printable and the first byte of text always is, which is the whole test.

The header itself is `xx xx ww hh`: `ffff` or a small pair, then two layout
bytes that scale with the length of the line — `08` on a two-line balloon,
`$58` on a sixteen-line one. The exact geometry is not pinned down; see
[12-open-questions.md](12-open-questions.md) item 6.

**Empty slots exist and mean something.** An entry of `0`, or a record that is
a header with no text, is a slot nobody filled. The scan finds 23 of them
across 2,109 slots. Only two are null pointers — `icons.all` slots 0 and 22, in
the table of inventory descriptions — and four more are the same four indices
in two different copies of one table; see
[10-leftovers.md](10-leftovers.md).

## How the four languages sit on the disc

Most text blobs hold all four languages one after another, separated by a run
of **exactly 160 zero bytes**. `part4.dat`'s text blob, 65,274 bytes:

```
     0 ..  2,337   English   the dialogue, with the offset table at its head
 2,497 .. 17,823   English   the descriptions
17,983 .. 34,680   French
34,840 .. 51,372   German
51,532 .. 65,274   Italian
```

The offset table at the head indexes only the English sections. The
translations are reached by adding a per-language base, which is why the pad
is a fixed 160 bytes and why the blocks are positionally parallel.

The same line, four times:

```
EN  Landing Bay - REF.28b
    This landing bay serves the Palladon District area and as such is ...
FR  Baie d'atterrissage - REF.28b
    Cette baie d'atterrissage dessert le district de Palladon. ...
DE  Landeplatz - REF.28b
    Dies ist der Landeplatz f<81>r den Palladon-Distrikt und daher generel...
```

Each room says how long its four blocks are: the longword at `+$6a` of the
overlay's header points to four lengths, English, French, German and Italian,
and the engine copies the one it wants to where the text is read. `all.all` and
`icons.all` have the same four offsets in `code.prg`.

## Encoding

**7-bit ASCII plus CP437 for the accented range.** 23 distinct high bytes are
used and every one of them is a character these four languages need:

```
0x81 x723  u-diaeresis    0x82 x1968 e-acute      0x84 x529  a-diaeresis
0x85 x634  a-grave        0x8A x934  e-grave      0x94 x353  o-diaeresis
0xE1 x487  sharp-s        0x80 x132  C-cedilla    0x87 x134  c-cedilla
0x88 x275  e-circumflex   0x97 x143  u-grave      0x8D x129  i-grave
0x95 x106  o-grave        0x8B x89   i-diaeresis  0x9A x76   U-diaeresis
0x96 x73   u-circumflex   0x93 x70   o-circumflex 0x8E x61   A-diaeresis
0x99 x43   O-diaeresis    0x8C x42   i-circumflex 0x83 x35   a-circumflex
0x90 x10   E-acute        0x89 x1    e-diaeresis
```

Nothing outside CP437's accented block appears, and nothing inside it that
these languages do not use. That is the cleanest encoding story in the set —
Banshee needed CP437 *plus* a private substitution for Danish, HeroQuest II
remapped accents onto punctuation, and this one simply uses the code page.

`e-diaeresis` appears **once** in 602 KB, which is the sort of number that
only turns up if you count.

`code.prg` carries the fold table at unpacked offset 73,304, mapping the high
range onto base letters (`A`, `E`, `I`, `O`, `U`, `Y`, `N`, `F`) for whatever
needs an unaccented form.

## Markup

The text stream carries control bytes. Counts from the four intro blobs,
which are the same 16 records in four languages:

| byte | EN | FR | DE | IT |
|---|---:|---:|---:|---:|
| `0x01` | 46 | 46 | 44 | 46 |
| `0x04` | 11 | 11 | 11 | 11 |
| `0x0a` (newline) | 884 | 889 | 869 | 896 |
| `0x0b` | 14 | 14 | 14 | 14 |
| `0x12` | 3 | 3 | 3 | 3 |
| `0x1a` | 14 | 14 | 14 | 14 |
| `0x80` | 14 | 15 | 14 | 14 |
| `0x96` | 1 | 2 | 1 | 1 |
| `0xc8`, `0xfa` | 1 each | 1 each | 1 each | 1 each |

`0x0b`, `0x1a` and `0x80` appear exactly 14 times in every language and
`0x04` exactly 11, which is what a page-break or a picture-change code looks
like: it is a property of the presentation, not of the words. `0x0a` tracks
the length of the translation, as a newline should.

Those are the intro's codes. The information terminals inside the game use a
different set, `$F0`–`$FF`, with operands: see
[05-script-engine.md](05-script-engine.md), section 2.

## The interface

`all.all` holds the whole front end in 108 slots. Slots 0–25 and 36 are the
interface labels — **23 verbs and four modes**:

```
verbs   PICKUP  LOOK  COMMUNICATE  ACTION  JUMP  DUCK  ATTACK  MIND
        INSERT  PUSH/PULL  EAT/DRINK  WEAR  THROW  GIVE  COMBINE  USE
        OPERATE  EXAMINE  SHOUT  TALK  WHISPER  MIND BOLT  OPEN/CLOSE
modes   OPTIONS  INVENTORY  INFO  DISK I/O
```

**Only thirteen of the 23 verbs have a button** (`python3 tools/engine.py`).
`COMMUNICATE`, `ACTION`, `DUCK`, `MIND`, `GIVE`, `OPERATE`, `EXAMINE`, `SHOUT`,
`WHISPER` and `MIND BOLT` are labels that no menu shows: a larger design, or an
earlier one.

The rest of `all.all` is the refusal messages (`You can't pick that up!`,
`Get real!`, `You aren't carrying anything!`), the connecting words the parser
splices into sentences (`into`, `at`, `to`, `on`, `with`), the inventory item
names, and the save-disk system described in
[10-leftovers.md](10-leftovers.md).

`icons.all` holds 39 inventory descriptions, two slots empty:

```
 1  A metal fragment with jagged, broken edges.
 2  This has the familiar look of some kind of circuit board, though with
    some very strange components on it.
 3  A decidedly average lump of asteroid rock.
 5  A piece of highly reflective metal.  How it ended up in that ventilation
    duct is anybody`s guess.
 8  Handy wrist-computer built into the arm of your utility suit.
```

Note the character in "anybody`s guess" above: it is a backtick, U+0060, not
an apostrophe — one key to the left on an Amiga keyboard, in a text that
elsewhere uses the apostrophe correctly.

## The credits, and the absence of a version

`all.all` record 30:

```
UNIVERSE
Copyright Core Design 1994
Programmed by Gary Antcliffe
Graphics by Rolf Mohr,
Stuart Atkinson And
Jim Bottomley-Mason
Music by Martin Iveson
```

That is the disc's own statement of studio and year, and it agrees with the
PVD's publisher field. `D J Pocock`, the preparer, appears nowhere on the
disc — the third Pocock master in a row where the name leads nowhere.

**There is no version string anywhere.** No `$VER:` in any game file; the only
two on the disc belong to `SetPatch` and `noopenwb`. No naked build banner
either — nothing between an `rts` and the next routine, no date. (There is a
crash panel, with no version on it: see [10-leftovers.md](10-leftovers.md).) On Banshee 23 bytes of banner dated the disc; on Fire & Ice a
developer panel did. Here the only datable thing is the timestamp log, and
that is enough (see [02-filesystem.md](02-filesystem.md)) — but the *release*
version of the game is not recoverable from the disc, and that is the answer.

## Sample: an in-game conversation

From `part9.dat`, depth 2, 63 slots of which three are empty:

```
  0  02062258  The P.T.V. descends through the radiant atmosphere of Coros,
                lit up by numerous bright suns born from the Great White Hole...
  1  ffff1408  Hello friends.  My name is Boris.
  2  ffff1808  Greetings good fellows.  Is this Coros?
  3  ffff1828  (And my name is Snarglip, professional smuggler and this is my
                sideki... erm... partner, IQB3 - an advanced dr...
  4  0c091408  MEAN AND NASTY SORTS <bzzzz>
  5  ffff1418  Yes, of course it's Coros!! Are you trying to tell us that you
                don't know?
  6  0c081410  COROS!! <bzzzzz> DON'T KNOW?.... <bzzzz...click>
```

The `0c09`/`0c08` headers belong to the droid IQB3 and the `ffff` ones to the
characters who speak in a normal balloon, so the first two header bytes select
who is talking or where the balloon goes. Records 45, 51 and 61 are empty and
record 57 is a header with no text.
