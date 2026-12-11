# The conformance suite

This directory is the conformance suite of ltr8-uuid: cases of texts, octets and answers, in JSON,
that every port must answer as stated. Each port has one test, its reader, that reads every file
here and checks every case against the library. This README is everything a reader's author needs.
Its first sections are the contract every ltr8 hub's suite shares, held byte for byte with
ltr8-io-standards' `docs/case-format.md`; the later ones are this hub's format, options, values,
reasons and families.

A port reads the suite at a hub commit it pins. Until the library moves to its ports, the TSON
implementations, which build it first, read this directory from a sibling checkout.

<!-- common: begin -->
## Discovery

The suite is every regular file in this directory whose name ends in `.json`, matched
case-sensitively, and nothing in its subdirectories. There is no manifest and no order: a reader
lists the directory, reads each such file, and runs every case in it. A file of another name, this
README among them, is no part of the suite. Each of these is a fault: an entry whose name ends in
`.json` that is not a regular file, a directory or a symbolic link among them; a suite of no file;
a suite whose files hold no case.

## A file

A file is ASCII alone: every byte is a printable ASCII character (0x20 to 0x7E) or a line feed
(0x0A), and there is no byte order mark. It is strict JSON (RFC 8259): no object holds a key
twice, no number is `NaN` or `Infinity`, and nothing follows the object but its final line feed.
`null` appears nowhere. A reader's JSON parser may keep the last of a repeated key, so a reader is
not asked to catch one: the hub's own checker does, and a port reads a pinned commit that passed
it.

A file is one JSON object with exactly these keys:

- `family`: a string equal to the file's name without `.json`.
- `about`: a string, one sentence ending in `.`, saying what the family aims at.
- `cases`: an array of cases, possibly empty.

The layout of a file is fixed, so that a port's test may read a file, write it back as text of its
own, and compare the two. A file is these lines, each ended by a line feed:

- `{"family": F, "about": A, "cases": [`, where `F` and `A` are the two strings;
- each case, one a line, each line but the last ended by `,` before its line feed;
- `]}`.

Within a line, `, ` separates the members of an object or an array, `: ` follows a key, and there
is no other space outside a string. The keys of a case, and of a refusal, are in the order this
README lists them; the keys of every other object, `options` and each object within a value, are
in ascending order of their names, compared as ASCII. A number is an integer, written in decimal
digits with `-` before a negative one, no leading zero, no fraction and no exponent, and its
magnitude is at most 9007199254740991 (2^53 - 1): a quantity that can be larger is a string, in the
form the hub's README states. In a string, `"` and `\` are written `\"` and `\\`; backspace, form
feed, line feed, carriage return and tab `\b`, `\f`, `\n`, `\r` and `\t`; every other character
below U+0020 or above U+007E `\uXXXX`, in four lower-case hexadecimal digits, a supplementary
character as the two escapes of its UTF-16 surrogate pair; every other character, `/` among them,
as itself. This is what Python's `json.dumps` writes with `ensure_ascii=True` and its default
separators. A reader's JSON parser decodes every escape alike, and judging a case needs none of
this layout.

## A case

A case is a JSON object with these keys, in this order:

- `id`: a string `FAMILY.NAME`, where `FAMILY` is its file's family and `NAME` matches
  `[a-z0-9-]+(\.[a-z0-9-]+)*`. An id is unique in the whole suite and never reused for another
  case. A reader reports a failure by it.
- `format`: a string, the question asked: one of the formats this README's table lists. A format
  reads a text to a value, writes a value as text, or both.
- `options`: absent, or an object of the options the question is asked under, each named and
  valued as this README's table of options says for the format. An option the object does not
  name is unset. Which reads the question is asked of follows from it (Judging a case).
- At most one of:
  - `input`: a text value (below), read by the format.
  - `octets`: a string of lower-case base16 digits, the octets read by a format this README says
    reads octets. It is used only where the octets are no UTF-8 of a text; a text's octets are
    stated as its `input`.
  - `value`: a value, in the shape this README gives the format, written by it.
- Then:
  - with `input` or `octets`, exactly one of `refused` and `accepted`, and `written` beside
    `accepted` exactly when this README says the format writes;
  - with `value`, exactly one of `refused` and `written`;
  - with none of the three, `refused`, holding `options`: the options build no parser.
- `refused`: an object with exactly one of these, in this order:
  - `reason`, a string, one of the format's reasons in this README, and `index`, an integer of
    zero or more. With `input` or `octets`, the port refuses the text with its syntax refusal, of
    that reason, at that index, and `index` is absent exactly where this README says the reason
    names no position. With `value`, the port's writer refuses the value with its refusal of that
    reason, and `index` is absent: a value has no position.
  - `constraint`, a string, the name of the option the value read breaks, as `options` names it,
    or of a rule this README lists for the format: one its parser holds every value to, which no
    option sets. The text is of the format, and the port refuses its value with its constraint
    refusal, naming that option or rule.
  - `options`, the value `true`: building a parser with the case's options is refused.
- `accepted`: the value read, in the shape this README gives the format. A format that asks only
  whether a text is of it reads no value, and its `accepted` is `true`.
- `written`: a text value, the text the format writes for the value: the value read, for a case
  with `input` or `octets`, or `value`.

## Text values

A text value is a sequence of Unicode code points, written in one of two ways:

- a JSON string, whose escapes the reader's JSON parser decodes. A string never holds a lone
  surrogate, escaped or not; a surrogate pair's escapes denote the one supplementary code point
  they encode.
- exactly when the text holds a lone surrogate (a code point from U+D800 to U+DFFF), a JSON array
  of its code points, each an integer from 0 to 1114111 (0x10FFFF). An array never holds a high
  surrogate directly followed by a low one.

"Exactly when" holds both ways: an array that holds no lone surrogate, the empty array among them,
is a fault, and so is a string that holds a lone surrogate. A port whose string type cannot hold a
lone surrogate declares that it lacks the capability `lone_surrogates` (below).

## Indexes and lengths

An index counts the code points of the text read from its start, the first being 0, a
supplementary character counting as one; the end of the text is its length. Where the input is
`octets`, or a port reads a case's `input` as its UTF-8 octets, the index counts octets instead:
the octet index of the code-point index `i` is the length of the UTF-8 encoding of the text's
first `i` code points. A port whose own index counts another unit, UTF-16 units in Java and
JavaScript or octets in Go and Rust, converts it before comparing. The conversion is exact: an
index stands before a character or at the end, never inside one.

A length a format judges a text by, a whole number of quanta or a maximum, counts code points too,
unless this README says otherwise for the format. Most texts are ASCII, where every unit agrees. A
length an option states is another: it counts the value's own unit, which this README names for
the option, and not the text's.

## Judging a case

A case with no `options` is asked of every read the port has for the format: its plain reads and a
parser made with no option. A case with `options` is asked of the parser made with them alone. Of
each, the reader asks the question through every entry point it gives the format: the read that
refuses by raising, each read that answers without raising (an optional, a boolean), and a read of
a range of a larger text where the port has one, the index then counted from the start of the
larger text. It holds each to the case:

- **Refused, with a reason.** The raising read raises the port's syntax refusal for the format,
  whose reason is the case's and whose index is the case's, or has none where the case states
  none. Every other entry point refuses. A port that gives the format no raising read, only a
  boolean or an optional, is held to the verdict alone: the reason, which this README then names
  itself, and the index are checked only where this README says how the port answers them.
- **Refused, with a constraint.** The raising read raises the port's constraint refusal, naming
  the case's option or rule. Every other entry point refuses.
- **Refused, the options.** Building the parser with the case's options is refused. This is a
  verdict alone: a case never states why options admit nothing, and the names a port gives to why
  are its own, in its language's idiom.
- **Accepted.** Every entry point accepts, and the value read equals `accepted` as this README says
  for the format. Where the case holds `written`, the port's writer for the format, given the value
  read, writes exactly that text.
- **A value.** The reader makes the port's value from `value`, as this README says, and writes it:
  the text is exactly `written`, or the writer refuses with the reason `refused` names.

Raising anything else, a refusal of another type or reason, or any abnormal end, fails the case.
A case passes when all of this holds. Where this README allows a port another answer, a rule that
names the port's entry in the hub's `docs/differences.md` and allows that and nothing wider, a
reader holds the port to the rule.

## Capabilities

A capability is a question some cases ask that a port may be unable to ask. A case's content marks
each capability it asks, and there are three kinds:

- `octets`: a case holding `octets`. Reading octets is optional for a port.
- `lone_surrogates`: a case whose `input` or `written` is an array of code points.
- a writer's reason, named as the reason is: a `value` case refused for that reason. A port whose
  value cannot hold what the writer refuses for that reason lacks it.

The hub's README lists each capability a case of its suite marks, under the heading
`## The capabilities`, in a table of one row a capability: its name in backquotes, then the number
of cases it marks. A port declares each capability it lacks, and the hub's `docs/differences.md`
states each port's declarations. A reader is given its port's declarations. It skips exactly the
cases a declaration marks, and judges every other. A declaration that marks no case of the suite
fails the reader, and so does a skip that no declaration marks. No other case is skipped.

## Families

A family's name says the format it asks and what it aims at. A family whose answers rest on a
choice the library makes where its standard leaves one open, or on a place where the library
departs from its standard, is named `choice-…`, and its row in this README's table names the
document that makes the choice. Every other family's answers are the standard's.

A case on which a port and the standard, or the suite's own derivation, disagree is not in the
suite. It is in `../disputed/`, laid out as a family's file, each case holding after its other keys
a `dispute`: a string saying what each side answers and the clause of the standard. No reader reads
that directory; it waits for the owner's ruling, and then moves into the suite or out of the hub.

## When the suite and a reader disagree

A reader fails, as a fault of the suite and not as a case, on anything this README does not
describe:

- in the directory: an entry whose name ends in `.json` that is not a regular file; no file; no
  case in any file;
- in a file: a byte that is neither printable ASCII nor a line feed, or a byte order mark; a breach
  of strict JSON, where the reader's parser can tell; `null`; a `family` that is not the file's
  name;
- a key this README does not name, in a file, a case or a refusal; a key it requires that is
  missing; a case holding two of `input`, `octets` and `value`, or two of `refused`, `accepted` and
  `written` where one is allowed;
- a value of the wrong kind: a number that is no integer, a string holding a lone surrogate, an
  array of code points holding none, an `octets` that is no lower-case base16;
- a format, an option, a reason or a constraint this README does not list for the format;
- an id not of the form `FAMILY.NAME` of its file's family, or an id that appears twice.

A fault in a file fails the reader. Whether it goes on to judge that file's well-formed cases is
its own choice; it judges every other file.

## What a reader reports

A reader reports how many files it read, how many cases it ran, how many passed, how many it
skipped for each capability its port declares, each fault with its file, and, for each case that
failed, its id and what differed: the expected and the actual verdict, reason, index, constraint,
value or text, and the entry point that answered so. It passes only when no case failed and the
suite held no fault.
<!-- common: end -->

## The format

The suite has one format, `uuid`: RFC 9562's text of a UUID, read to its value and written back.
It reads a text, and the same text as ASCII or UTF-8 octets where a port reads octets; a case
whose input is octets that are no UTF-8 holds `octets`. Every accepted case holds `written`.

- **The text** is exactly 36 characters: groups of 8, 4, 4, 4 and 12 hexadecimal digits, separated
  by single hyphens (RFC 9562 section 4). A digit is ASCII `0`-`9`, `a`-`f` or `A`-`F`, the cases
  mixed at will. Nothing else is read: no braces, no `urn:uuid:` prefix, no form without hyphens,
  no space before or after, no digit of another script.
- **The characters are judged before the length**, from the first, and a text is refused at the
  first one out of place (`../../docs/answers.md`, A refusal). It is refused for its length only
  where every character it has, up to the 36th, is as the form requires. So every character before
  a refusal's index is ASCII, and the index is the same counted in code points, UTF-16 units or
  octets. An octet beyond ASCII is never a digit nor a hyphen.
- **Writing** gives RFC 9562's form in lower case.

## The reasons

| Reason | What is wrong | `index` |
|---|---|---|
| `DIGIT` | a character other than a hexadecimal digit where a digit belongs, a hyphen among them | that character |
| `SEPARATOR` | a character other than a hyphen at the 9th, 14th, 19th or 24th place | that character |
| `LENGTH` | every character up to the 36th is in place, and there are fewer than 36 or more | the end of a short text; 36, the 37th character, of a long one |

Every reason names an index.

## The value

`accepted` is an object of these members; `value`, a UUID to write, holds `most` and `least` alone.

| Member | What it is | When |
|---|---|---|
| `most` | the most significant 64 bits, the first 16 digits, as 16 lower-case hexadecimal digits | always |
| `least` | the least significant 64 bits, the last 16 digits, likewise | always |
| `variant` | `NCS_COMPATIBLE` (first digit of the fourth group `0`-`7`), `IETF` (`8`-`b`), `MICROSOFT_COMPATIBLE` (`c`, `d`), `RESERVED_FUTURE` (`e`, `f`): RFC 9562 section 4.1, Table 1 | always |
| `version` | the version field, 0 to 15, as it is | only where `variant` is `IETF` |
| `timestamp` | the timestamp field as RFC 9562 lays it out, a decimal string: 100-nanosecond intervals since 1582-10-15T00:00:00Z for versions 1 and 6, milliseconds since 1970-01-01T00:00:00Z for version 7 | only for versions 1, 6 and 7 |
| `unix_millis` | the time as milliseconds since 1970-01-01T00:00:00Z, rounded toward the past for versions 1 and 6 | with `timestamp` |
| `instant` | the time as an object of `seconds` since 1970-01-01T00:00:00Z, rounded toward the past, and `nanos`, 0 to 999,999,999, after them | with `timestamp` |

The 16 octets of the UUID are `most` then `least`, the first octet the most significant (RFC 9562
section 4). A reader holds the port's conversion to octets, and from them, to that: it is how the
suite states the octets both ways.

The order of UUIDs is by their 16 octets as unsigned numbers, the first most significant, which is
the order of their lower-case text (`../../docs/answers.md`, The order). No case states a pair; a
reader holds the port's order to it over the accepted values of the suite.

## The options

| Option | Value | Admits |
|---|---|---|
| `variants` | an array of variant names, as `variant` writes them | a UUID of a variant listed |
| `versions` | an array of integers | a UUID of the `IETF` variant whose version is listed |

A refusal by an option names it: `variants` where the UUID's variant is not listed in `variants`,
judged first; then `versions` where `versions` is set and the UUID is of another variant than
`IETF`, the only one with a version, or its version is not listed. A text not of the form is
refused for that first. A parser is not built, and the case is `{"options": true}`, where
`versions` holds a value outside 0 to 15, or is set while `variants` is set without `IETF`, which
would admit nothing. Options are the library's own surface, which RFC 9562 does not speak of.

A port whose constraint refusal names one refusal for a variant, whether `variants` or `versions`
refuses it, where `../../docs/differences.md` lists that as its difference, is held to the case's
option by the options: it is `variants` where that option is set and does not list the UUID's
variant, and `versions` otherwise.

## The capabilities

| Capability | Cases | A port lacks it where |
|---|---:|---|
| `octets` | 42 | it reads no octets |
| `lone_surrogates` | 2 | its string cannot hold a lone surrogate |

## The families

| Family | Cases | What it aims at | Answers from |
|---|---:|---|---|
| [`beyond-ascii`](beyond-ascii.json) | 141 | Digits and hyphens of other scripts, characters beyond the Basic Multilingual Plane, lone surrogates, in a digit's place and a hyphen's | RFC 9562 section 4; `docs/answers.md`, A refusal |
| [`choice-rfc-contradictions`](choice-rfc-contradictions.json) | 12 | The variant of a first digit `0`, and the order of version 1's time fields | `docs/answers.md`, Where RFC 9562 contradicts itself |
| [`choice-times`](choice-times.json) | 12 | Version 7 read to the millisecond whatever `rand_a` holds; the milliseconds of versions 1 and 6 rounded toward the past | `docs/answers.md`, What the time is; the Java module's README |
| [`choice-versions`](choice-versions.json) | 38 | The version answered as it is, 0 and 9 to 15 among them, and none for another variant | `docs/answers.md`, What the version is |
| [`digit-case`](digit-case.json) | 115 | Every digit in each group, in lower, upper and mixed case | RFC 9562 section 4 |
| [`first-fault`](first-fault.json) | 31 | Texts with more than one fault, forms other software writes among them | `docs/answers.md`, A refusal |
| [`grammar`](grammar.json) | 452 | Each of the 36 places given characters it does not take | RFC 9562 section 4 |
| [`lengths`](lengths.json) | 47 | Every prefix of a UUID, and texts longer than 36 characters | RFC 9562 section 4; `docs/answers.md`, A refusal |
| [`module-tables`](module-tables.json) | 24 | The refusals and reads the Java module's own tests state | as each case's |
| [`octets`](octets.json) | 42 | Octets that are no UTF-8, in a digit's place, a hyphen's and after the 36th | RFC 9562 section 4 |
| [`options`](options.json) | 110 | `variants` and `versions`, alone and together, after a syntax refusal, and refused | this README |
| [`rfc-examples`](rfc-examples.json) | 16 | Section 4's example, Appendix A's and B's test vectors, the Nil and Max UUIDs, the namespace IDs of RFC 4122 | RFC 9562 sections 4, 5.9, 5.10, Appendices A and B |
| [`sampled`](sampled.json) | 400 | Random UUIDs in random case, and each with one character changed, removed or added | as each case's |
| [`times`](times.json) | 91 | The time of versions 1, 6 and 7 at the ends of its field and each bit boundary, random times, and no time for other versions | RFC 9562 sections 5.1, 5.6, 5.7 |
| [`variants`](variants.json) | 75 | The variant of each first digit `1` to `f` of the fourth group | RFC 9562 section 4.1, Table 1 |
| [`versions`](versions.json) | 48 | Each version 1 to 8 in each digit of the IETF variant | RFC 9562 section 4.2 |
| [`writes`](writes.json) | 32 | Halves written as text, the sign bit of each set and clear | RFC 9562 section 4 |
| Total | 1,686 | | |

Every verdict and every value in the suite is computed twice: by `../tools/write_cases.py`'s own
scan, written from this README, and by a regular expression written from RFC 9562 section 4 with
Python's `uuid` module for the value, the variant, the version and the version 1 time; the times of
versions 6 and 7 are read from the layouts of sections 5.6 and 5.7 apart from either, and the
Appendix A vectors of versions 3 and 5 are held to Python's `uuid3` and `uuid5`. A case is written
only where the two agree. The reason and the index are the scan's, by the rules above; the RFC
names neither.

## Disputed cases

`../disputed/` holds the cases on which a port and this suite differ, out of the suite until the
owner rules. There are none, and the directory is absent: the Java port answers every case as
stated.

## The tools

They are in [`../tools/`](../tools/) and need Python 3.11 or later and nothing else.

```bash
python3 conformance/tools/write_cases.py        # writes the families and the disputed cases
python3 conformance/tools/write_cases.py --check
python3 conformance/tools/check.py              # the contract, the format, this table, the writer
python3 conformance/tools/check.py --cases DIR  # another directory, without the writer
python3 conformance/tools/ltr8cases.py plant --kind answer --out DIR  # a copy with wrong answers
python3 conformance/tools/ltr8cases.py plant --kind layout --out DIR  # a copy with breaches
ruff check conformance/tools           # the lint, by tools/ruff.toml; it needs ruff
ruff format --check conformance/tools  # the layout, by the same
```

`ltr8cases.py` and `ruff.toml` are ltr8-io-standards' shared code, copied byte for byte; they are
changed there and synced. A new case goes at the end of its group in `write_cases.py`, so that no
id moves; a new family is a new file here, written by the tool, with its row in the table above.
