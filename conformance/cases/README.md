# The conformance suite

This directory is the conformance suite of ltr8-uuid: cases of texts, octets, values and answers,
in JSON, that every port must answer as stated. Each port has one test, its reader, that reads
every file here and checks every case against the library. This README is everything a reader's
author needs. Its first sections are the contract every ltr8 hub's suite shares, held byte for byte
with ltr8-io-standards' `docs/case-format.md`; the later ones are this hub's formats, options,
values, reasons, writes and families.

A port reads the suite at a hub commit it pins, or from a checkout the hub's checker has passed.

The cases are written to version 3 of the case format.

## The limits

A limit is a refusal that no option moves, by the owner's rule of 2026-12-16
(ltr8-io-standards `docs/limits.md`): its receiver must store the value another way, or use
another reader. A case refused for a limit states its refusal as any other, and a reader maps
this list onto its port's kind of refusal.

No refusal of this library is a limit.

<!-- common: begin -->
## The version

This is version 3 of the case format. The version is raised when a reader written to the last one
would misread a case. The hub's README states the version its cases are written to on a line of
its own, before this contract, reading exactly `The cases are written to version N of the case
format.`, and the hub's checker holds that line to the version it checks. A reader states the
versions it reads. It finds that line first, and a suite with no such line, or of a version it
does not read, is refused as a fault whose message names the version found and the versions the
reader reads; no case of it is judged.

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
not asked to catch one: the hub's own checker does, and a port reads a pinned commit, or a checkout
the hub's checker has passed.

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
- `options`: absent, or an object of the options the question is asked under, each named and valued
  as this README's table of options says for the format, for its read and its write alike. An
  option the object does not name is unset, and one this README gives a default then holds it.
  Which reads and writes the question is asked of follows from the object (Judging a case). An
  option whose value is a list is the set the list holds, never a way of saying the option is unset.
  A list this README says admits what it holds admits nothing when it is empty, so no parser is made
  with it and the case refuses the options; a list that excludes what it holds excludes nothing when
  it is empty, and the parser is made as the options are written.
- At most one of:
  - `input`: a text value (below), read by the format.
  - `octets`: a string of lower-case base16 digits, the octets read by a format this README says
    reads octets. It is used only where the octets are no UTF-8 of a text; a text's octets are
    stated as its `input`.
  - `value`: a value, in the shape this README gives the format, written by it under the case's
    `options`, or under none where it holds none.
- Then:
  - with `input` or `octets`, exactly one of `refused` and `accepted`, and `written` beside
    `accepted` exactly where this README says, of the format, that an accepted read holds it. A
    format may write values, through `value` cases, while its reads hold none, as where two hosts'
    types write two texts for one value read: one that reduces a rational and one that keeps its
    terms as read;
  - with `value`, exactly one of `refused` and `written`;
  - with none of the three, `refused`, holding `options`: the options build no parser.
- `refused`: an object with exactly one of these, in this order:
  - `reason`, a string, and `index`, an integer of zero or more. With `input` or `octets`, the
    reason is one of the format's reasons of a read in this README, and the port refuses the text
    with its syntax refusal, of that reason, at that index, and `index` is absent exactly where
    this README says the reason names no position. With `value`, the reason is a reason of a read
    of the format or one of its writer's reasons (Judging a case, A writer's reason), the port's
    write refuses the value for it, and `index` is absent: a value has no position, and the case
    states no text the write would have made. Where the reason is a read's, the port's refusal
    still carries its index into that text (Indexes and lengths), which the reader does not
    compare.
  - `constraint`, a string, the name of the option broken, as `options` names it, which the case
    sets or which has a default; or of a rule this README lists for the format: one its parser holds
    every value to, which no option sets. The port refuses with its constraint refusal, naming that
    option or rule, and no index. What breaks it is the value read, from a text of the format,
    unless this README says that the constraint is on the text, or that it is judged of the text
    before its form, as a length in the value's unit counted from the text's size: then the text is
    refused for it whether or not it is of the format, and a text not of the format gives no value.
    With `value`, the port's write refuses the value for it: the value breaks it, or the text the
    write would write breaks a length. A port names a constraint as it names the option or the rule,
    in its own casing: `max_length` is `MAX_LENGTH` or `maxLength`, and nothing else.
  - beside a `constraint` that bounds a length, `min_length`, `max_length` or `length`, and
    beside no other, `count`: an integer of zero or more, the count the bound was held to
    (Indexes and lengths). A read's refusal for a length of two units that the text is within
    holds none.
  - `options`, the value `true`: building a parser with the case's options is refused.
- `accepted`: the value read, in the shape this README gives the format. A format that answers
  only whether a text is of it reads no value: its `accepted` is `true` where the text is of it
  and `false` where it is not, and its `refused` is only ever the options.
- `written`: a text value, the text the format writes for the value under the case's options: the
  value read, for a case with `input` or `octets`, or `value`.

## Text values

A text value is a sequence of Unicode code points. Every string in a case is one: an `input`, a
`written`, and any string within a `value`, an `accepted` or an option. Each is written in one of
two ways:

- a JSON string, whose escapes the reader's JSON parser decodes. A string never holds a lone
  surrogate, escaped or not; a surrogate pair's escapes denote the one supplementary code point
  they encode.
- exactly when the text holds a lone surrogate (a code point from U+D800 to U+DFFF), a JSON array
  of its code points, each an integer from 0 to 1114111 (0x10FFFF). An array never holds a high
  surrogate directly followed by a low one.

"Exactly when" holds both ways: an array that holds no lone surrogate, the empty array among them,
is a fault where a text is, and so is a string that holds a lone surrogate. No shape a hub gives a
value holds an array of integers one of which is from 55296 to 57343 (U+D800 to U+DFFF) but as a
text, so a reader tells a text written as an array by its content. A port whose string type
cannot hold a lone surrogate declares that it lacks the capability `lone_surrogates` (below).

A text that holds a lone surrogate has no octets: no UTF-8 encodes it, and it is never read as
octets. An encoder that writes another character in its place, as JavaScript's `TextEncoder` writes
U+FFFD and Java's `String.getBytes` a question mark, gives the octets of another text, so a reader
that reads a case's `input` as its UTF-8 octets asks no such read of such an input.

## Indexes and lengths

An index counts the code points of the text read from its start, the first being 0, a
supplementary character counting as one; the end of the text is its length. Where the input is
`octets`, or a port reads a case's `input` as its UTF-8 octets, the index counts octets instead:
the octet index of the code-point index `i` is the length of the UTF-8 encoding of the text's
first `i` code points. A port whose own index counts another unit, UTF-16 units in Java and
JavaScript or octets in Go and Rust, converts it before comparing. The conversion is exact: an
index stands before a character or at the end, never inside one. A port's index that falls
outside the text, or inside a character, fails the case; the reader takes for no index only the
port's sign of none, below.

A refusal's index has one rule, in every port. It counts from the start of the text, and not from
the start of a range of it that is read or written: of a read and of a write of a text, the text is
the caller's own. A refusal whose reason names no place carries no index: a port gives -1 where its
index is an integer that cannot be absent, as in Java and Go, and an absent index otherwise, as
`undefined` and `None`. A caller passes it through unchanged and reads no character by it. A write
of a text is refused as the read of that text, with the read's index. A write of a value refused for
a reason a read gives is refused as the read of the text the write would have made: the same reason,
and the same index, into that text. A case states no index for a writer's reason; a port's refusal
for one carries an index only where the hub's README says what it names, into the value the write
was given and counted as every index is, and no index otherwise. The index a caller's refusal is
handed counts from the start of the text it is handed with: where a write of a range hands it the
range's text, the index is into that text, and the library's own refusal, which carries the caller's
whole text, counts from that text's start. A case states the index of a read and of a write of a
text; it states none of a write of a value, since it states no text the write would have made, and
the reader compares none there, so that a port's own tests hold it.

A length a format judges a text by, a whole number of quanta or a maximum, counts code points too,
unless this README says otherwise for the format. Most texts are ASCII, where every unit agrees. A
length an option states of the value counts the value's own unit, which this README names for the
option.

A length an option states of the text counts its code points too, in every port. A lone surrogate
counts one, and so does a surrogate pair. Where the input is `octets`, each well-formed character of
their UTF-8 counts one, and so does each maximal subpart of an ill-formed sequence (the Unicode
Standard, section 3.9), the one U+FFFD a decoder puts in its place: `E2 82` is one, and `ED A0 80`,
the octets of an encoded surrogate, three.

A refusal for a length holds its `count` in the unit of the length it bounds, but as the next
paragraph says of a length of two units. Of a read, it is the code points of the text read, counted
as above, or the value's own unit where this README says the option counts the value. Of a write, it
is the same count of the text the write would have written, or of the value where the option counts
the value. The bound the count was held to is no key of a case (Judging a case, A refusal's
figures).

A length this README says counts the text in one read and the value in another, as a `max_length`
that holds a text's code points and, of a read that makes a value of more digits than its text, the
value's digits written out, is a length of two units. A refusal for one holds its `count` where the
text itself breaks the bound: the text's code points. Where the text is within the bound and the
value written out broke it, the refusal holds no `count`: the case states none, a port's refusal
carries none, which is the absent figure of its language, and a reader holds that it is absent. A
write of a text refuses as the read does. A write's refusal of a value for such a length always
holds one: the code points of the text it would have written. For an accepted text, a text written
and a write, a length of two units is a length on the text. A read whose text breaks the bound is
refused for a constraint on the text, and is not read again. A read whose text is within the bound
is refused for a constraint on the value, which broke it: it is read again and written again
(Judging a case, Refused, with a constraint), the length left out holding its default, or the figure
this README gives the read again, and not its ceiling, and the write's refusal is taken by its
constraint and a count that breaks the case's bound, since the case states none.

## Judging a case

A case with no `options` is asked of every read and every write the port has for the format: its
plain ones, and those of a parser made with no option. A case with `options` is asked of the
parser made with them alone. A parser is what a port makes from options to read the format, and to
write it where the format writes; in a port that has formats, it is the format made from them. The
questions a port may answer for a format are these, and the hub's `docs/surface.md` gives each
port's name for each:

- a read that raises a refusal;
- a read that answers nothing where it refuses, an absent value;
- a read that answers whether the text is of the format;
- a read of octets;
- a read of a range of a larger text, where both a refusal's index and an accepted read's end
  count from the larger text's start;
- the making of a parser from options;
- the judgement of a value by the options, which answers the option or rule it breaks, or none;
- why and where a text is refused, answered without raising;
- a write of a value, of each host type the port writes for the format, into a text and, where the
  port writes octets, into octets;
- a write by parts;
- a write of a text, which writes the text as given;
- the check of a write, which answers whether a value, its parts or a text would be written.

In a language that raises nothing, as Go and Rust, the read that raises a refusal is the one that
returns it as an error. What this contract says of a refusal raised holds of one returned.

A reader asks a case through every one of these its port has. A port that lacks a question
declares nothing for it and skips no case: it may have no read of a range, no refusal answered
without raising, no write by parts, no write of a text, or no check of a write. A port that has
the question but cannot ask a case of it declares a capability (below): one whose write takes no
options declares `write_options`, and skips each `value` that holds an option this README's list
of the writer's options does not. The reader holds each answer to the case:

- **Refused, with a reason.** The raising read raises the port's syntax refusal for the format,
  whose reason is the case's and whose index is the case's, or has none where the case states none.
  The refusal answered without raising gives the same. Every other read refuses. A port that gives
  the format no raising read, only a boolean or an absent value, is held to the verdict alone.
- **Refused, with a constraint.** The raising read raises the port's constraint refusal, naming the
  case's option or rule and carrying the case's `count` where it holds one, and no count where the
  case holds none, of a length of two units, and the refusal answered without raising gives the
  same. Every other read refuses. The judgement of the value names the same too. To have the value,
  the reader reads the text again with the case's options, leaving out each that names a constraint
  on the value. One that names a constraint on the text stays, and so does one that says how a text
  is read. The reader then asks the judgement of that value by all the case's options, and writes
  that value through every write of the parser made with them all, and of no other: no bound is
  lifted for the write again, as a spelling out of bounds lifts one, and nothing it refuses is read
  back. Each write refuses as the rule of
  a write (below) says, in the read's order: the reader takes the case's constraint, with the case's
  `count` where it holds one, and of a length of two units the case holds no count for, with a count
  that breaks the case's bound, or a refusal for a length that the case sets, which the text the
  write would write breaks, and nothing else. For such a length it compares no `count`, since the
  case states no text written. A hub writes no case refused for a constraint on the value read whose
  value, written again under all the case's options, has a text that breaks a length held by its
  default, which the case does not set. Where a format has such a value, the hub states that write
  as a `value` case of its own, refused for that length with its `count`. The hub's checker cannot
  see such a case, since a refused read states no value: the hub's generator holds it. A length this
  README says counts the value is a constraint on the value as any other: its value is read again
  and written again, and the write's `count`, of the same value, is the case's. The reader asks
  neither where the constraint is on the text, as a length that counts the text is, since no value
  is judged and a write chooses its own spelling, nor where no read of the port gives the value, as
  where each holds the rule that is broken, or where the text, read without the constraint, is
  refused. Where a constraint left out is itself a length, its default holds in the read again, as
  for any option the case does not set, and not its ceiling; where this README says the read again
  sets it to a figure of its own, as the format's greatest length, the reader reads again so.
- **Refused, the options.** Making the parser with the case's options is refused. This is a
  verdict alone: a case never states why options admit nothing, and the names a port gives to why
  are its own, in its language's idiom.
- **Accepted.** Every read accepts, and the value read equals `accepted` as this README says for the
  format; the judgement of it by the case's options names nothing. Where the case holds `written`,
  every write of the parser the case is asked of, given the value read, writes exactly that text,
  but where the case is a spelling out of bounds (below). Wherever a reader asks a parser to write
  `written`, here and in a spelling out of bounds, it asks that same parser to read `written`, and
  holds the value it reads to the value the case's read gave, as the rule of a write says: the same
  value. The equality is of the values, as this README states them. Where `accepted` states a form
  and not only a value, as of a part not written or a magnitude as written, the read back is held to
  what this README says a read back of the form gives, and not to the form: a hub whose `accepted`
  is a form states that in its README. A `value` case is no part of this: its write may round. A
  format that answers whether answers `true` or `false` through every read, as `accepted` states.
- **A value.** The reader makes the port's value from `value`, as this README says, and writes it
  through every write of the parser the case is asked of: each writes exactly `written`, or each
  refuses as `refused` states. A refusal with a reason gives that reason; one with a constraint
  names it, with the case's `count` where it holds one. A write's refusal for a reason of a read
  names the index that read gives, into the text the write would have written (Indexes and
  lengths); a case names none, and the reader compares none.

**The rule of a write.** A write of a value appends a text that the same parser reads back as the
same value. It judges the value as that read would judge the text it would write, in the read's
order, a length first, once no writer's reason refuses it: it refuses where that read would refuse
the text, with the refusal the read would give, and it refuses a value the format cannot spell, for
a writer's reason (below). A writer's reason is judged first, before the lengths and every option: a
value the form cannot spell has no text to judge, and a value past the library's range is refused
for it whatever its text's length. So where a value read is refused for a `max`, and the text its
write would write is shorter than the case's `min_length`, the write is refused for `min_length`. A
write past a bound on a run of digits is refused for the reason `## The bounds of a run of digits`
gives, with the read's kind (The kind of a write's refusal), and no index is compared. Its one
exception is a spelling out of bounds. The cases state the rule, and the reader holds it by them and
by the questions below.

**The kind of a write's refusal.** A writer's reason, a row of `## The writer's reasons`, is given
with the port's refusal for a value it cannot write, whose name the hub's `docs/surface.md` gives,
whether a read has a reason of that name or not. A reason of a read that is no row of that table is
given with the port's syntax refusal, of that reason, or with its limit refusal where this README
lists the reason as a limit (A limit). A constraint is given with the port's constraint refusal,
naming it, or with its limit refusal where this README lists it as a limit. No index of a write's
refusal is compared. A write that refuses with another kind than this, or with another reason or
constraint, fails the case, and so does one that refuses where the case states `written`, or writes
where it states a refusal. A port that declares `write_reasons` is held to the verdict alone.

**A spelling out of bounds.** A case may hold a bound that judges a text's spelling, a length, a run
of digits or a text's exact value, by setting it or, but for a text's exact value, by its default,
which the text read keeps and `written` breaks: a duration read from `P1D` under a `max_length` of 3
is written `PT24H`. Then the write of the value read is refused for that bound. For a length, it is
refused with the constraint the bound is named for, and the code points of `written` as its `count`.
For a run of digits, it is refused with the reason this README gives the bound, and no index is
compared. For a text's exact value, it is refused with the constraint the bound is named for, and no
count, where the suite states it so (below). This README names each option of a format that bounds a
run of digits, and the reason a run out of bounds gives, under the heading
`## The bounds of a run of digits`, outside this contract, in a table of `Option`, `Of` and
`Reason`: the option in backquotes, the formats, each in backquotes, and the reason, a reason of a
read, in backquotes. The hub's checker holds the table and the bounds its `check.py` names to each
other. A hub whose formats bound no run of digits has no such section.

The parser that writes `written` is made with the case's options, each bound that `written` breaks
lifted: a `max_length` on the text, which the case sets or which holds by its default, to the
format's ceiling (A limit), since no parser of the format is made with more, and any other bound
that the case sets, a `min_length`, a `length`, a bound on a run of digits or of a text's exact
value, left out. It writes exactly `written`, and reads `written` back as the value read (Accepted).
Where `written` is longer than the ceiling, no parser can be made that reads it; where this README
states no ceiling for the case's options, as where each row of the format in the table of ceilings
names a `with` option the case does not set, the case has no figure to lift `max_length` to; and
where it breaks a bound but `max_length` that holds by its default, the case states no figure to
lift the default to: then the reader asks the refused write alone, and no parser is asked to write
`written` or to read it back. A length that this README says counts the value judges no spelling,
and is no part of this exception: the value read is the value written. The ceiling is this
exception's alone: the read again of a value refused for a constraint, and its write again, take
none (Refused, with a constraint).

A bound may judge a text's exact value where the value read is rounded, as a step does: a text that
is a multiple of the step may be read as a value whose own text is not. This README names each such
option of a format under the heading `## The bounds of a text's exact value`, outside this contract,
in a table of `Option` and `Of`: the option in backquotes, and the formats, each in backquotes. Such
a bound has no default. The hub's checker holds the table and the bounds its `check.py` names to
each other, and faults such a bound that has a default. For an accepted case that sets such a bound
and holds `written`, the parser made with the case's options but that one writes exactly `written`,
and reads it back as the value read (Accepted), and the write under the case's options follows the
rule of a write: it refuses as the read of `written` under those options refuses. The suite states
that read. Where the write is refused, it holds a case of the same format and options whose `input`
is that `written`, and whose `refused` is that bound alone. A reader looks for it by its format, its
options and its text among the cases refused for that bound: the accepted case itself, whose
`written` may be its `input`, is none, and nor is a case of another format or of other options.
Where there is one so refused, the reader expects the write of the value read refused for that
constraint, and compares no count; where there is none, the write writes `written`. A reader
computes no step. Where the hub gives its own `write`, the hub's checker holds that each accepted
case whose value it refuses for such a bound has that case.

**A write of a text.** For every case with `input`, a port that has a write of a text asks it of the
parser the case is asked of. Where the case is accepted, the write appends the input exactly as
given: not `accepted`, and not `written`. Where it is refused, the write refuses as the read does,
with the same reason and index, or the same constraint and `count`, and no count where the case
holds none. A case with `octets` asks no write of a text. A write of a range of a larger text counts
a refusal's index from the larger text's start, as a read of a range does; a caller's refusal handed
the range's text alone is handed the index into that text (Indexes and lengths). Which of this
README's formats a port's write of a text answers for is the hub's `docs/surface.md`'s to say. A
format whose value holds its text as given may be written by this write alone: where this README
says so of the format, and not of each case, no case of the format holds `written` or `value`, and a
port's write of its value is asked as the write of that text.

The suite asks a write of a value only of a value a read gives or a `value` case states. A hub
states, for each constraint of a format that writes a value, that a write of a value can break, at
least one `value` case refused for it, and the hub's checker holds it, so that a write that skips a
judgement of its format fails. The write again of a value refused for a constraint on the value
reaches such a write too. A write that skips a judgement only on a path that no case reaches passes
still, and a port's own tests hold it. This README lists each constraint of a format that writes a
value that no write of a value can break, and why, under the heading
`## The constraints no write breaks`, outside this contract, in a table of `Constraint`, `Of` and a
last cell that says why: the constraint in backquotes, and the formats, each in backquotes. No
`value` case is refused for one, and the hub's checker holds both. A README with none has no such
section.

**A write by parts.** Which parts a write takes, and in which types, is each port's own, as a
read's value function is, and no case states them. A port that has a write by parts asks it of
every case whose value its parts can be made from, a `value` or the value read, and holds it to the
case's answer. Parts that make no value, as a month of 13, are the port's own to refuse.

**One answer.** A refused write writes nothing: the text it appends to holds what it held before,
and a destination of octets the octets it held. Every write a port asks of a case gives the case's
one answer, through a host type, its parts, a destination of octets and the write of a text alike,
and the check of a write answers true exactly where the write succeeds.

**A host type that holds less than the value.** A write of a host type that holds less than the
value, as an instant holds no offset, is asked only of the values that type holds exactly, and of
each of those it gives the case's one answer. A value the type cannot hold exactly is no question of
that write: the reader asks it of the port's other writes. A read into such a type is held to the
part of `accepted` that the type holds. What the type loses, and how a caller keeps it, is in the
hub's `docs/differences.md`, as this README says for the format.

**A reader's own tests.** A port's reader proves each comparison it makes, by its own tests and
not by the suite. For each kind of answer it compares, a test gives it a planted answer of that
kind, wrong, in place of the port's, and the reader fails it: the verdict, the reason, the index,
the constraint, the kind of the refusal, the count, the bound where the port's refusal carries
one, the value read, the text written, the check of a write, and a refused write that appends to
its sink. A comparison that no planted answer fails compares nothing. The tests show, too:

- the name a reader records for each question is taken from the call it makes, and the names are
  held to the format's public surface both ways, by reflection, or where a language has none, by
  reading the source or the documentation's data in a test;
- each case is held to the set of entry points its shape must be asked through, and the suite to a
  tally of them;
- each entry point answering wrongly alone fails the reader;
- a ranged entry point is asked inside a larger text, with text on either side, and planted reading
  from the larger text's start and to its end, under each host type it is asked of;
- a caller's refusal, given where the port takes one, is proved to be the one that refuses;
- the end a write into octets answers is planted wrong, and fails the reader;
- a sink that holds text before an accepted write keeps it, and a write that clears it first fails
  the reader;
- every loop of the reader, and of the port's own tests, that advances by an answer of the library
  ends whatever the library answers, and a test plants each answer that would keep it going: a start
  before the last end, an end not past its start, and an end past the range. A fault of the library
  fails a case by name, and does not hang the run or exhaust its memory;
- the case a reader takes as the partner of a bound of a text's exact value is one refused for that
  bound: an accepted case whose `written` is its `input` is not taken for its own partner, and a
  case of another format or of other options is not taken;
- this README's sections are checked inside the entry point that every test uses.

**A writer's reason** is a reason this README lists under the heading `## The writer's reasons`, and
nothing else makes one. The hub lists there each reason a write gives for a value that no read of
the format gives: a year past 9999 where the form has four digits, a lone surrogate in a token. A
name is a writer's reason and a reason of a read only where it is the same fault in both, as a
magnitude past the library's range is, and it then takes a row, and a write gives it as a writer's
reason (The kind of a write's refusal). A reason of a read that a write gives for a value some read
gives, as a digit the case's options bound, takes none. The list is outside this contract and apart
from the reasons of a read, in a table of `Reason`, `Of` and `What is wrong`: the reason in
backquotes, then the formats it is of, each in backquotes. A hub whose formats have none says
`No format of this library has a writer's reason.` in its place. A case refused for a writer's
reason states no index (Indexes and lengths). Each that a case states is a capability of its own
name (Capabilities), and a reason of a read that is no writer's reason is none. The hub's checker
holds the table to the suite: each reason is a writer's reason of each format its row names, a
`value` of each is refused for it, but where its row says no case (below), and each writer's reason
of a format has a row. A reason a port's write gives only for a host value that no value of this
README's shape can state, as an offset with seconds where the shape holds minutes, is no writer's
reason of the suite and has no row: the hub's `docs/differences.md` names it, and the port's own
tests hold it. A value the shape can state is no
such value, however rare: its reason takes a row and a case.

A reason whose value no file of the suite can hold, as a value of more octets than a file is let be,
has a row whose last cell begins `no case:`, with the colon, and then says why. No case states it,
it marks no capability, and no port declares it; the hub's checker holds that no `value` is refused
for it. Each port's own tests hold it, as the hub's `docs/adding-a-port.md` says: the greatest value
written, the next refused for the reason, and the refusal holding nothing of the value. The checker
cannot tell a value no file can hold from a case no one has written. The mark is for the first
alone.

**A refusal's figures** are stated by rule, and only a length's count by a key. A length's bound is
the option the constraint names, as the case sets it or by the default this README states. A limit's
bound is the figure of this README's list of limits (A limit). A bound on the value is the option as
the case sets it, and so is a figure this README states of an option, as an integer's width. A
reader holds a port's count and its bound to these where the port's refusal carries them. Every
library's own refusal for a length carries its count beside its bound, so every port's refusal
carries the count, but a refusal for a length of two units that the value written out broke and the
text did not, which carries the absent figure; a port whose refusal does not carry it yet declares
`count` (Capabilities). The hub's checker holds a count to break its bound, and, where the length
counts the text, to be the code points of the case's text. Of a length of two units it holds a
read's refusal to hold the text's code points where the text breaks the bound and no count where the
text is within it, and a write's to hold a count that breaks the bound. It cannot count the value's
own unit, an identifier after its form or the octets an encoded text decodes to, nor the text a
refused write would have written, nor a run of digits. It cannot judge a `value` by a bound on the
value, set or by default. A hub's `check.py` may give a format its own means of a write, `write`,
and the checker then holds every `value` case of the format to it, both ways: whether it is written
or refused, the reason or the constraint, the text and the count. Without one, a `value` written
past a bound on the value, as a count of seconds past its default `max`, passes it. What else the
checker cannot see, the hub's own `check.py` holds where it can.

What a refusal carries, by this contract, is its reason and its index, or no index where the
reason names no place (Indexes and lengths); or its constraint, and a length's count. A port's own
refusal may also carry three things more that its format hands a caller's refusal beside the text
and its range: the format's form, a host's reason, and a UUID's variant and version bits. It may
carry nothing more of what a caller's refusal is handed, and no case states the three. A refusal
holds nothing of the input, in every port, and is safe to log. Its message states the reason, the
index, counted from the start of the text, and a length or a count. No message, field or cause holds
a character or an octet of the input, quoted or otherwise: no field returns the text, and no
refusal keeps a host's error as its cause. An argument the caller gave, a limit, an index or a code
point, is outside the rule, and so are the three. None of them is a character or an octet of the
input. A UUID's version is four bits of the value and its variant up to three: they are facts of
the value the constraint judged, and the rule against holding the input is of its characters and
octets. A caller that shows its text quotes it itself, with ltr8-unicode-units' quotation. The
words of a message are each port's own, and no case states them. Raising anything else, a refusal
of another type or reason, or any abnormal end, fails the case. A case passes when all of this
holds. Where this README allows a port another answer, a rule that names the port's entry in the
hub's `docs/differences.md` and allows that and nothing wider, a reader holds the port to the rule.

## Capabilities

A capability is a question some cases ask, or a part of an answer some cases state, that a port may
be unable to give. A case's content marks each capability it asks, and there are six kinds:

- `octets`: a case holding `octets`. Reading octets is optional for a port.
- `lone_surrogates`: a case holding a text written as an array of code points, anywhere.
- a writer's reason, named as the reason is: a `value` case refused for that reason, one of its
  format's writer's reasons, a reason of a read too or not. A port whose value cannot hold what the
  writer refuses for that reason lacks it. A `value` refused for a reason of a read that is no
  writer's reason marks none.
- `write_options`: a `value` case holding an option that this README's list of the writer's
  options does not hold for its format. The list is under the heading `## The writer's options`,
  outside this contract, in a table of `Option` and `Of`: the option in backquotes, then the
  formats whose every port's write takes it, each in backquotes. It holds only options this README
  listed as a writer's at version 2. A hub with none says
  `No option of this library is a writer's.` in its place. The hub's checker holds the list and
  the writer's options its `check.py` names to each other. A port whose write takes no options
  lacks `write_options`.
- a capability of the hub's own, which its README states in one sentence: what in a case's content
  marks it, and what a port lacks that cannot ask it.
- a capability of an answer: `write_reasons`, which a `value` case that is refused marks, and
  `count`, which a refusal holding `count` marks. A port lacks `write_reasons` whose write's
  refusal carries no reason or constraint as data, and `count` whose refusal for a length carries
  no count. A read's refusal for a length of two units that holds no count marks nothing.

The hub's README lists each capability a case of its suite marks, under the heading
`## The capabilities`, in a table of one row a capability: its name in backquotes, then the number
of cases it marks. The two capabilities of an answer have their rows in every README, at 0 where
no case marks one. A port declares each capability it lacks, and the hub's `docs/differences.md`
states each port's declarations. A reader is given its port's declarations. It skips exactly the
cases a declaration marks, and judges every other, but a capability of an answer skips no case: a
reader whose port declares `write_reasons` holds every refused write, of a case or asked by a rule
above, to the verdict alone, and one whose port declares `count` compares no count. A port may
declare a capability of an answer whatever the suite marks, since the rules above ask refused
writes and counts of cases that mark neither. A declaration of any other capability that marks no
case of the suite fails the reader, and so does a skip that no declaration marks. No other case is
skipped.

## A limit

A limit is a refusal that no option moves (`docs/limits.md` of ltr8-io-standards): its receiver
must store the value another way, or use another reader. The case format has no kind of refusal for
it.

- The hub's README lists its limits under `## The limits`, outside this contract. A table of
  `Refusal`, `Reads`, `What it holds` and `Bound` has a row for each: the reason or constraint in
  backquotes, and the formats it applies to. A hub with no limit says `No refusal of this library
  is a limit.` in its place. A second table, of `` `max_length` of ``, `Default` and `Ceiling`,
  gives the ceiling of each format that holds a `max_length`, eight times its default. A row's
  first cell names its formats, each in backquotes, and may go on with `with` and one or more
  options, each in backquotes, each an option of each of its formats: its default and its ceiling
  are then a case's only where the case sets each of those options, to other than `false`.
- A limit is a refusal of a read: its remedy is another reader. A writer's reason that is no
  reason of a read is no limit, and a row of one is a fault. A write refused for a limit's
  constraint, or for a limit's reason that is no writer's reason, gives the port's limit refusal,
  as its read does. A write that meets what a read calls a limit, where its name is a writer's
  reason of the format, gives it as a writer's reason (The kind of a write's refusal).
- A case refused for a limit states its refusal as any other: a `reason`, or a `constraint`.
- A reader maps the list onto its port's kind of refusal, and the cases need no other key. A
  limit's bound is the figure the list states. A refusal for a `max_length` at its ceiling holds
  its `count` as every refusal for a length does.
- A `max_length` past its ceiling builds no parser: a case that sets one holds no `input`, `octets`
  or `value`, and is refused its options. So no parser reads a text longer than the ceiling of a
  `max_length` on the text, and none writes one: a case states of such a text a refusal alone, of a
  read, of a write of a value, or of the write of the value read where its `written` is past the
  ceiling (Judging a case, A spelling out of bounds).
- The hub's checker holds the list to the suite: each reason or constraint is one of each format
  the row reads, and a text of each format is refused with it; each ceiling is eight times its
  default, and each option a row names after `with` is one of its formats; each format with a
  `max_length` has a row, whose default the hub's `check.py` names; and a case that sets a
  `max_length` past its ceiling holds no subject.

## Families

A family's name says the format it asks and what it aims at. A family whose answers rest on a
choice the library makes where its standard leaves one open, or on a place where the library
departs from its standard, is named `choice-…`, and its row in this README's table names the
document that makes the choice. Where such a choice is met within a family of the standard's
answers, this README lists it instead, under the heading `## The choices`, in a table of one row a
choice whose last cell names, each in backquotes, the ids of the cases that rest on it; the hub's
checker holds each id to the suite. A hub with no such choice has no such section. Every other
answer is the standard's.

A case on which a port and the standard, or the suite's own derivation, disagree is not in the
suite. It is in `../disputed/`, laid out as a family's file, each case holding after its other keys
a `dispute`: a string saying what each side answers and the clause of the standard. No reader reads
that directory; it waits for the owner's ruling, and then moves into the suite or out of the hub.

## When the suite and a reader disagree

A reader fails, as a fault of the suite and not as a case, on anything this README does not
describe:

- in the README: no line stating the version, or a version the reader does not read;
- in the directory: an entry whose name ends in `.json` that is not a regular file; no file; no
  case in any file;
- in a file: a byte that is neither printable ASCII nor a line feed, or a byte order mark; a breach
  of strict JSON, where the reader's parser can tell; `null`; a `family` that is not the file's
  name;
- a key this README does not name, in a file, a case or a refusal; a key it requires that is
  missing; a case holding two of `input`, `octets` and `value`, or two of `refused`, `accepted` and
  `written` where one is allowed;
- a value of the wrong kind: a number that is no integer, a string holding a lone surrogate, an
  array of code points holding none where a text is, an `octets` that is no lower-case base16;
- a format, an option, a reason or a constraint this README does not list for the format; a writer's
  reason that is no reason of a read of the format, beside `input` or `octets`;
- a `count` beside a refusal that is not for a length, or a refusal for a length without one, but
  a read's of a length of two units that the text is within, where a `count` is the fault;
- an id not of the form `FAMILY.NAME` of its file's family, or an id that appears twice.

A fault in a file fails the reader. Whether it goes on to judge that file's well-formed cases is
its own choice; it judges every other file.

## What a reader reports

A reader reports how many files it read, how many cases it ran, how many passed, how many it
skipped for each capability its port declares, each capability of an answer it declares, each
fault with its file, and, for each case that failed, its id and what differed: the expected and
the actual verdict, reason, index, constraint, count, value or text, and the entry point that
answered so, a write among them. It passes only when no case failed and the
suite held no fault.
<!-- common: end -->

## The formats

The suite has three formats, each a form of a UUID's text, read to its value and written back. Each
reads a text, and the same text as ASCII or UTF-8 octets where a port reads octets; a case whose
input is octets that are no UTF-8 holds `octets`. Every accepted case holds `written`, the write of
the value read under the case's options. A case holding a `value` writes it, under its `options`
where it holds some.

| Format | Its text | Length | The places that hold no digit, from 0 | Example |
|---|---|---:|---|---|
| `uuid` | RFC 9562's: groups of 8, 4, 4, 4 and 12 hexadecimal digits, separated by single hyphens (section 4) | 36 | a hyphen at 8, 13, 18 and 23 | `f81d4fae-7dec-11d0-a765-00a0c91e6bf6` |
| `uuid-compact` | the 32 hexadecimal digits of `uuid`'s text, with no hyphen | 32 | none | `f81d4fae7dec11d0a76500a0c91e6bf6` |
| `uuid-braced` | the 36 characters of `uuid`'s text inside `{` and `}`: [MS-DTYP] section 2.3.4.3's curly braced GUID string | 38 | `{` at 0, a hyphen at 9, 14, 19 and 24, and `}` at 37 | `{f81d4fae-7dec-11d0-a765-00a0c91e6bf6}` |

Each format reads its own form alone, and writes its own form alone. A text of one form is refused
by each other format as any text out of place is (The reasons): `uuid` refuses the 32 digits for
`SEPARATOR` at 8 and a braced text for `DIGIT` at 0; `uuid-compact` refuses the 36 characters for
`DIGIT` at 8 and a braced text for `DIGIT` at 0; and `uuid-braced` refuses either of the others for
`SEPARATOR` at 0. The three are texts of one value: a text of each form of one UUID reads to the
same value, and a `value` is written by each format in its own form.

RFC 9562 states the 36 characters of `uuid`. The text of `uuid-braced` is Microsoft's curly braced
GUID string, [MS-DTYP] section 2.3.4.3
(https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/222af2d3-5c00-4899-bc87-ed4c6515e80d):
its ABNF is `"{" UUID "}"`, where `UUID` is the string form of RFC 4122 section 3, the 36
characters. `uuid-braced` reads that text, and nothing wider. [MS-DTYP] says nothing of the case of
the digits; RFC 4122 section 3, which it names, writes them in lower case and reads them in either
case, as each format here does. This README cites no specification for the text of `uuid-compact`:
it is the 32 digits, which each host names in its own way, as Python's `uuid.UUID.hex` answers them.
The reasons, the indexes and the write of `uuid-compact` and `uuid-braced` are this README's, as the
options are (The options).

A port has one format type, whose option `form` picks the text it reads and writes: `HYPHENATED`,
`COMPACT` or `BRACED`, and `HYPHENATED` where it is unset. The parser a case of `uuid` is asked of
is the port's format made with the case's options and no `form`, or the form `HYPHENATED`; that of
a case of `uuid-compact` is the format made with the case's options and the form `COMPACT`; and
that of a case of `uuid-braced` the format made with them and the form `BRACED`. A case's
`options` never name `form`, since its format says it. [`docs/surface.md`](../../docs/surface.md)
gives each port's spelling of the option, where a port has it.

- **The text** is exactly of its form's length. A digit is ASCII `0`-`9`, `a`-`f` or `A`-`F`, the
  cases mixed at will, and a place that holds no digit takes its one character. Nothing else is
  read: no `urn:uuid:` prefix, no parentheses, no space before or after, no digit of another
  script, and no text of another form.
- **The characters are judged before the length**, from the first, and a text is refused at the
  first one out of place (`../../docs/answers.md`, A refusal). It is refused for its length only
  where every character it has, up to the form's last, is as the form requires. So every character
  before a refusal's index is ASCII, and the index is the same counted in code points, UTF-16 units
  or octets. An octet beyond ASCII is never a digit, a hyphen nor a brace.
- **A port whose string is octets**, as Go's is, or whose read takes either, as a read in Rust may,
  asks each of its reads of a text and of its octets alike. Each octet is judged alone, and is one
  of the form's places, whether it begins a character, continues one or does neither. So the octets
  `eda080`, the three that UTF-8 would give a surrogate, are refused at the first of them, as any
  other octet beyond ASCII is. They are no lone surrogate, which has no octets (Text values). An
  octet of any kind after all the form's places are in place is refused for `LENGTH` at the form's
  length: 36, 32 or 38.
- **Writing** gives the format's form in lower case, each place that holds no digit with its one
  character: one spelling, of the form's length, the same under every option. The read takes a
  digit in either case, which is the form's and no option's, and no option of this library admits
  another spelling, so a text read in upper case is written in lower case, under options or none:
  `digit-case` and `writing-options.upper-case` state it, and their families of each other form.

## The reasons

| Reason | What is wrong | `index` |
|---|---|---|
| `DIGIT` | a character other than a hexadecimal digit where a digit belongs, a hyphen or a brace among them | that character |
| `SEPARATOR` | a character other than the form's own in a place that holds no digit: other than a hyphen at the 9th, 14th, 19th or 24th place of `uuid`; other than `{` at the first place of `uuid-braced`, a hyphen at its 10th, 15th, 20th or 25th, or `}` at its 38th | that character |
| `LENGTH` | every character up to the form's last is in place, and there are fewer than the form's length or more | the end of a short text; the form's length, its next character, of a long one |

Every reason names an index. Where each occurs under each format, the index counted from 0:

| Format | `DIGIT` | `SEPARATOR` | `LENGTH` of a shorter text | `LENGTH` of a longer text |
|---|---|---|---|---|
| `uuid` | at a digit's place | at 8, 13, 18 or 23 | at its end | at 36 |
| `uuid-compact` | at any place, 0 to 31 | never: every place holds a digit | at its end | at 32 |
| `uuid-braced` | at a digit's place, from 1 to 36 | at 0, 9, 14, 19, 24 or 37 | at its end | at 38 |

So under `uuid-braced` the text with its closing brace missing is refused for `LENGTH` at 37, as
any shorter text whose every character is in place is. Another character in that place, a 13th
digit of the last group among them, is `SEPARATOR` at 37. A digit short, the `}` stands where a
digit belongs, which is `DIGIT` at 36. A brace where a digit belongs is `DIGIT`, and one where a
hyphen belongs is `SEPARATOR`. Under `uuid` and `uuid-compact` a brace is `DIGIT` wherever it
stands.

## The value

`accepted` is an object of these members; `value`, a UUID to write, holds `octets` alone. A
`value` case may hold `options`, either or both of the format's (The options), and is asked of the
parser made with them. It answers `written`, or a refusal for the option the value breaks, which
names no index (The options, A write).

| Member | What it is | When |
|---|---|---|
| `octets` | the UUID's 16 octets, the first the most significant, as 32 lower-case hexadecimal digits: its 32 digits in lower case without the hyphens | always |
| `variant` | `NCS_COMPATIBLE` (first digit of the fourth group `0`-`7`), `IETF` (`8`-`b`), `MICROSOFT_COMPATIBLE` (`c`, `d`), `RESERVED_FUTURE` (`e`, `f`): RFC 9562 section 4.1, Table 1 | always |
| `version` | the version field, 0 to 15, as it is | only where `variant` is `IETF` |
| `timestamp` | the timestamp field as RFC 9562 lays it out, a decimal string: 100-nanosecond intervals since 1582-10-15T00:00:00Z for versions 1 and 6, milliseconds since 1970-01-01T00:00:00Z for version 7 | only for versions 1, 6 and 7 |
| `unix_millis` | the time as milliseconds since 1970-01-01T00:00:00Z, rounded toward the past for versions 1 and 6 | with `timestamp` |
| `instant` | the time exactly, as a decimal string of the nanoseconds since 1970-01-01T00:00:00Z, with `-` before a time before it | with `timestamp` |

The value is the same UUID under each format: a text of each form of one UUID reads to the same
`accepted`, and a `value` holds the same `octets` whichever format writes it. A form is the
format's, and a value has none.

The order of the octets is RFC 9562 section 4's, the first octet the most significant. A reader
holds the port's conversion to octets, and from them, to `octets`: it is how the suite states the
octets both ways. `unix_millis` is `instant` divided by 1,000,000 and rounded toward the past.

`timestamp` and `unix_millis` are within a signed integer of 64 bits, and `instant` is not: version
7 goes to 281474976710655000000, in the year 10889, and version 1 from -12219292800000000000. A
reader compares it as an integer of any size, or as whole seconds and the nanoseconds past them. The
type a port answers the exact time in is its own, and holds every one of them with nothing lost.

A port may make a UUID from octets of any number, as from an array or a slice. It refuses any number
but 16, and drops none. No case states one, and each port tests 15 and 17 for itself.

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
would admit nothing. Both lists admit what they hold, so either set to the empty list admits
nothing, and builds no parser. Options are the library's own surface, which RFC 9562 does not
speak of.

A language tells an option that is unset from one set to the empty list in its own way, as `None`
and an empty list in Python, and `nil` and an empty slice that is not `nil` in Go. `docs/surface.md`
says which. A list is a set: one that names a thing twice admits what it would named once, and the
order of its members is nothing to it. `writing-options.variants` and `writing-options.versions`
state a list that names one twice; a port whose type for a list holds no member twice is given the
set, which answers the same. Where a language lets a caller list what is no variant, or no whole
number as a version, the port refuses it as its language refuses a wrong argument. No case states
either, and each port tests them for itself.

A port whose type for a version cannot hold an integer that a case lists cannot be given it, and
that is its refusal. Three cases list one, `options.refused.2`, `options.refused.4` and
`options.refused.5`: below 0, and 2^53 - 1 of either sign. Its reader passes those that its type
cannot hold, as cases run and not skipped, and asserts their number.

No option is of the text's length. Each form bounds it, at 36 characters in `uuid`, 32 in
`uuid-compact` and 38 in `uuid-braced`, and a longer text is refused for `LENGTH` at that index: its
first 37, 33 or 39 characters fix the verdict, the reason and the index, and a port may read the
rest to state the text's length in code points. So no case holds a `count`: the contract puts one
only beside a constraint that bounds a length, `min_length`, `max_length` or `length`, and this
library has none. `LENGTH` is a reason of the form, which names an index and no count. A write of a
value, whose text is always of its form's length, is never refused for it; a write of a text is
refused for it as the read of that text is (A write of a text, in the contract above).

**A write.** A write takes the same options as the read, and judges the value as the read of the
text it would write is judged (The rule of a write, in the contract above): `variants` first, then
`versions`, the first that the value breaks named as the constraint, with no index and no count. It
refuses nothing else. Every 128 bits have a text in every form, so no value is refused for want of
one (The writer's reasons), and the text is always of the form and of its length, so no reason of a
read refuses a write of a value. Under every option each format writes its one spelling, lower case
(The formats).
The value of a text refused for an option, written again under all the case's options, is refused
for that option, since no length and no other option can refuse it first. No format holds a length
by default either, so no case refused for an option has a value whose text, written again, breaks
one (Refused, with a constraint, in the contract above), and the writer needs no guard for it.

The family `writing-options` states writes under options, and `uuid-compact-writing-options` and
`uuid-braced-writing-options` state the same of their formats:

- each set of variants against a UUID at each first digit of the fourth group that bounds a variant,
  `0`, `7`, `8`, `b`, `c`, `d`, `e` and `f`, so that each bound is met from both sides: each variant
  alone, two together, all four, two sets with a gap, a variant between the two listed and refused,
  one of them out of Table 1's order, and a set that names a variant twice;
- each set of versions against a UUID of the `IETF` variant at each version listed, its neighbours,
  and 0 and 15, the ends of the field: one version, two with a gap, 0 alone, 15 alone, all sixteen,
  each of them written, and a set that names a version twice;
- a UUID of another variant whose version digit is listed, the Nil and the Max UUIDs among them,
  refused for `versions`;
- both options: a UUID both refuse is refused for `variants`, judged first, and one of a variant
  listed that has no version is refused for `versions`;
- the Nil UUID, of the variant `NCS_COMPATIBLE`, and the Max, of `RESERVED_FUTURE`, under each
  variant alone;
- texts in upper case and mixed case read under options, each written in lower case where the
  options admit it and refused, read and written again, where they do not.

**What a write's refusal is handed.** A case states the constraint a write is refused for, and
nothing more. The case format has no key for the variant or the version found, and a refusal holds
nothing of the input (Judging a case, in the contract above, What a refusal carries). Both are the
value's own, which its `octets` state: the variant by the first digit of the fourth group, as The
value says, and the four version bits, 0 to 15, by the first digit of the third group, whatever the
variant. A port whose write hands them to a caller's refusal, or whose own refusal carries them,
holds them to the value by its own tests ([`docs/adding-a-port.md`](../../docs/adding-a-port.md)).
The Java's, the TypeScript's, the Python's and the Go's own refusals hold the constraint alone. The
Rust's takes no refusal of a caller's, and its own `UuidParserError::Constraint` carries the
variant and the version bits beside the constraint, as What a refusal carries allows.

## The writer's reasons

No format of this library has a writer's reason.

Every 128 bits are a UUID, and every UUID has a text of each form, so no value of this README's
shape is one a form cannot spell, and none is past a range of the library. No write of a
value is refused for a reason: it is refused only for an option, as a constraint.

## The writer's options

No option of this library is a writer's.

At version 2 of the case format this README listed no option as a writer's, and no `value` held
one. A write takes both options all the same (The options, A write). A `value` case holding
`variants` or `versions` marks `write_options` (The capabilities), and a port whose write takes no
options declares it.

## The capabilities

`write_options` marks every `value` case that holds an option (The writer's options).
`write_reasons` and `count` are capabilities of an answer, which skip no case: a port that declares
`write_reasons` is held to the verdict alone of every write refused, and one that declares `count`
compares no count. No case holds a `count` (The options), so its row is 0, and a reader holds a
port's count only where a rule asks one, which no rule of this suite does.

No capability marks the cases of `uuid-compact` and `uuid-braced`, and this README states none of
its own. A port's reader asks them once its format holds the forms, and until then reads the suite
at a commit it pins from before they were written (The formats).

| Capability | Cases | A port lacks it where |
|---|---:|---|
| `octets` | 494 | it reads no octets |
| `lone_surrogates` | 8 | its string cannot hold a lone surrogate, or is octets |
| `write_options` | 456 | its write takes no options |
| `write_reasons` | 288 | its write's refusal carries no reason or constraint as data |
| `count` | 0 | its refusal for a length carries no count |

Each port's declarations are in [`docs/differences.md`](../../docs/differences.md).

## The families

| Family | Cases | What it aims at | Answers from |
|---|---:|---|---|
| [`beyond-ascii`](beyond-ascii.json) | 141 | Digits and hyphens of other scripts, characters beyond the Basic Multilingual Plane, lone surrogates, in a digit's place and a hyphen's | RFC 9562 section 4; `docs/answers.md`, A refusal |
| [`choice-rfc-contradictions`](choice-rfc-contradictions.json) | 12 | The variant of a first digit `0`, and the order of version 1's time fields | `docs/answers.md`, Where RFC 9562 contradicts itself |
| [`choice-times`](choice-times.json) | 12 | Version 7 read to the millisecond whatever `rand_a` holds; the milliseconds of versions 1 and 6 rounded toward the past | `docs/answers.md`, What the time is |
| [`choice-versions`](choice-versions.json) | 38 | The version answered as it is, 0 and 9 to 15 among them, and none for another variant | `docs/answers.md`, What the version is |
| [`digit-case`](digit-case.json) | 115 | Every digit in each group, in lower, upper and mixed case | RFC 9562 section 4 |
| [`first-fault`](first-fault.json) | 42 | Texts with more than one fault, forms other software writes among them; a sign or an underscore in a digit's place, the first of each group among them, which a host's own conversion of digits may take | `docs/answers.md`, A refusal |
| [`grammar`](grammar.json) | 452 | Each of the 36 places given characters it does not take | RFC 9562 section 4 |
| [`lengths`](lengths.json) | 47 | Every prefix of a UUID, and texts longer than 36 characters | RFC 9562 section 4; `docs/answers.md`, A refusal |
| [`module-tables`](module-tables.json) | 24 | Refusals and reads first stated as one port's test tables; no port is the reference, and each answer is derived as every other case's | as each case's |
| [`octets`](octets.json) | 165 | Octets that are no UTF-8: in each place, alone, cut short where the text ends and after the 36th, beside a whole character beyond ASCII, beside a fault in ASCII, and under options | RFC 9562 section 4 |
| [`options`](options.json) | 114 | `variants` and `versions`, alone and together, after a syntax refusal, and refused, empty among them | this README |
| [`rfc-examples`](rfc-examples.json) | 16 | Section 4's example, Appendix A's and B's test vectors, the Nil and Max UUIDs, the namespace IDs of RFC 4122 | RFC 9562 sections 4, 5.9, 5.10, Appendices A and B |
| [`sampled`](sampled.json) | 400 | Random UUIDs in random case, and each with one character changed, removed or added | as each case's |
| [`times`](times.json) | 91 | The time of versions 1, 6 and 7 at the ends of its field and each bit boundary, random times, and no time for other versions | RFC 9562 sections 5.1, 5.6, 5.7 |
| [`variants`](variants.json) | 75 | The variant of each first digit `1` to `f` of the fourth group | RFC 9562 section 4.1, Table 1 |
| [`versions`](versions.json) | 48 | Each version 1 to 8 in each digit of the IETF variant | RFC 9562 section 4.2 |
| [`writes`](writes.json) | 32 | 16 octets written as text, the high bit of the first and the ninth octet each set and clear | RFC 9562 section 4 |
| [`writing-options`](writing-options.json) | 161 | UUIDs written under `variants` and `versions`: each variant at the digits that bound it and past them, sets with a gap among them, each version listed and its neighbours, a member named twice, a version of another variant, both options with `variants` judged first, and texts in upper case read under options and written in lower case | this README, The options |
| [`uuid-braced-digit-case`](uuid-braced-digit-case.json) | 115 | `digit-case`'s texts in braces | this README, The formats |
| [`uuid-braced-beyond-ascii`](uuid-braced-beyond-ascii.json) | 110 | `beyond-ascii`'s characters, and fullwidth braces, at a brace's place at each end, at the first and the last digit and at a hyphen's place, and before the text; its texts of digits of other scripts in braces; a lone surrogate at each brace's place and at the first and last digit | this README, The formats and The reasons |
| [`uuid-braced-first-fault`](uuid-braced-first-fault.json) | 36 | Texts with more than one fault under `uuid-braced`: the text of each other form, `urn:uuid:` and parentheses, a 13th digit in the last group, a digit short, braces doubled, swapped and of another kind; a sign or an underscore in a digit's place, the first of each group among them, which a host's own conversion of digits may take | this README, The formats and The reasons |
| [`uuid-braced-grammar`](uuid-braced-grammar.json) | 480 | Each of the 38 places given characters it does not take, a brace in a digit's place and in a hyphen's among them | this README, The formats and The reasons |
| [`uuid-braced-lengths`](uuid-braced-lengths.json) | 49 | Every prefix of a braced UUID, the one whose closing brace is missing among them, and texts longer than 38 characters | this README, The formats and The reasons |
| [`uuid-braced-octets`](uuid-braced-octets.json) | 174 | `octets`' octets in the braced form, a brace's place among those given an octet beyond ASCII | this README, The formats |
| [`uuid-braced-options`](uuid-braced-options.json) | 102 | `options`' texts in braces, under the same options; the options that build no parser are `options`' alone | this README, The options |
| [`uuid-braced-rfc-examples`](uuid-braced-rfc-examples.json) | 16 | `rfc-examples`' texts in braces, each read to the value it has under `uuid` | RFC 9562 sections 4, 5.9, 5.10, Appendices A and B; this README, The formats |
| [`uuid-braced-sampled`](uuid-braced-sampled.json) | 200 | Random UUIDs braced, in random case, and each with one character changed, removed or added | as each case's |
| [`uuid-braced-variants`](uuid-braced-variants.json) | 75 | `variants`' texts in braces | RFC 9562 section 4.1, Table 1; this README, The formats |
| [`uuid-braced-versions`](uuid-braced-versions.json) | 48 | `versions`' texts in braces | RFC 9562 section 4.2; this README, The formats |
| [`uuid-braced-writes`](uuid-braced-writes.json) | 32 | `writes`' values written in braces | this README, The formats |
| [`uuid-braced-writing-options`](uuid-braced-writing-options.json) | 161 | `writing-options`' values written in braces under the same options, and its texts in upper case braced | this README, The options |
| [`uuid-compact-digit-case`](uuid-compact-digit-case.json) | 115 | `digit-case`'s texts without their hyphens | this README, The formats |
| [`uuid-compact-beyond-ascii`](uuid-compact-beyond-ascii.json) | 81 | `beyond-ascii`'s characters at the first, the last and two inner digits, and before the text; its texts of digits of other scripts without their hyphens; a lone surrogate at the first and the last digit | this README, The formats and The reasons |
| [`uuid-compact-first-fault`](uuid-compact-first-fault.json) | 34 | Texts with more than one fault under `uuid-compact`: the text of each other form, `urn:uuid:` and parentheses, a `0x` prefix, hyphens out of place; a sign or an underscore in a digit's place, the first of each group of `uuid`'s layout among them, which a host's own conversion of digits may take | this README, The formats and The reasons |
| [`uuid-compact-grammar`](uuid-compact-grammar.json) | 416 | Each of the 32 places given characters it does not take, a hyphen and a brace among them | this README, The formats and The reasons |
| [`uuid-compact-lengths`](uuid-compact-lengths.json) | 43 | Every prefix of the 32 digits, and texts longer than 32 characters | this README, The formats and The reasons |
| [`uuid-compact-octets`](uuid-compact-octets.json) | 155 | `octets`' octets in the compact form | this README, The formats |
| [`uuid-compact-options`](uuid-compact-options.json) | 102 | `options`' texts without their hyphens, under the same options; the options that build no parser are `options`' alone | this README, The options |
| [`uuid-compact-rfc-examples`](uuid-compact-rfc-examples.json) | 16 | `rfc-examples`' texts without their hyphens, each read to the value it has under `uuid` | RFC 9562 sections 4, 5.9, 5.10, Appendices A and B; this README, The formats |
| [`uuid-compact-sampled`](uuid-compact-sampled.json) | 200 | Random UUIDs as 32 digits, in random case, and each with one character changed, removed or added | as each case's |
| [`uuid-compact-variants`](uuid-compact-variants.json) | 75 | `variants`' texts without their hyphens | RFC 9562 section 4.1, Table 1; this README, The formats |
| [`uuid-compact-versions`](uuid-compact-versions.json) | 48 | `versions`' texts without their hyphens | RFC 9562 section 4.2; this README, The formats |
| [`uuid-compact-writes`](uuid-compact-writes.json) | 32 | `writes`' values written as 32 digits | this README, The formats |
| [`uuid-compact-writing-options`](uuid-compact-writing-options.json) | 161 | `writing-options`' values written as 32 digits under the same options, and its texts in upper case without their hyphens | this README, The options |
| Total | 5,061 | | |

Every verdict and every value in the suite is computed twice: by `../tools/write_cases.py`'s own
scan, written from this README, and by a regular expression of each form, written from RFC 9562
section 4 for `uuid` and from The formats for `uuid-compact` and `uuid-braced`, with Python's `uuid`
module for the value, the variant, the version and the version 1 time; the times of versions 6 and 7
are read from the layouts of sections 5.6 and 5.7 apart from either, and the Appendix A vectors of
versions 3 and 5 are held to Python's `uuid3` and `uuid5`. A case is written only where the two
agree. The reason and the index are the scan's, by the rules above; the RFC names neither.

`../tools/check.py` reads every text and every octets of the suite again, sharing nothing with the
writer: a regular expression of each format's places, written from The formats, finds the longest
start of the text whose every character is in place, and The reasons give the verdict, the reason
and the index from it. It holds each case to them, and an accepted case's `octets` to the digits
that regular expression reads.

A write is computed twice too. The writer spells a value with Python's `uuid`, reads the text back
by the scan and by the regular expression, which must give the value in lower case, and judges it by
the options as the read of that text is judged. `../tools/check.py` gives the format a `write` of
its own, written from this README and sharing nothing with the writer: the variant from the three
high bits of the ninth octet, the version from the high four of the seventh, and the text from the
octets in their groups, joined as each format's form joins them. The shared checker holds every
`value` case to it, both ways: written or refused, the constraint and the text. `check.py` holds two
more answers to it, which the shared checker does not: the `written` of every accepted case, the
write of the value read under the case's options; and the value of every text refused for an option,
which is written again refused for that option.

## Disputed cases

`../disputed/` holds the cases on which a port and this suite differ, out of the suite until the
owner rules. There are none, and the directory is absent: no port disputes a case.

## The tools

They are in [`../tools/`](../tools/) and need Python 3.11 or later and nothing else.

```bash
python3 conformance/tools/write_cases.py        # writes the families and the disputed cases
python3 conformance/tools/write_cases.py --check
python3 conformance/tools/check.py              # the contract, the format, this table, the writer
python3 conformance/tools/check.py --cases DIR  # another directory, without the writer
python3 conformance/tools/ltr8cases.py plant --kind answer --out DIR  # a copy with wrong answers
python3 conformance/tools/ltr8cases.py plant --kind layout --out DIR  # a copy with breaches
python3 conformance/tools/ltr8cases.py plant --kind write --out DIR   # a copy with faults of writes
ruff check conformance/tools           # the lint, by tools/ruff.toml; it needs ruff
ruff format --check conformance/tools  # the layout, by the same
```

`ltr8cases.py` and `ruff.toml` are ltr8-io-standards' shared code, copied byte for byte; they are
changed there and synced. A new case goes at the end of its group in `write_cases.py`, so that no
id moves; a new family is a new file here, written by the tool, with its row in the table above.
