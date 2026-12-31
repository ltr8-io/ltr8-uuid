# Where the ports differ on purpose

A difference between two ports is a defect in one of them unless it is listed here. An entry says
what differs, why, and whether it changes an answer: one that does has a rule in the conformance
suite, named in the entry, so that the suite expects it and nothing else.

None that is listed changes an answer.

## Capability declarations

A port declares each capability of the suite it lacks, and its reader skips the cases that mark
it (`conformance/cases/README.md`, The capabilities).

| Port       | Declares it lacks |
| ---------- | ----------------- |
| Java       | none |
| TypeScript | none |
| Python     | none: its text is a `str` or octets, `bytes`, a `bytearray` or a `memoryview`. Its 1.0.0 declares `octets`: its text is a `str`, and bytes are a `TypeError` |
| Go         | `lone_surrogates`: its text is bytes, and a lone surrogate has none in UTF-8 |
| Rust       | `lone_surrogates`: its text is UTF-8 or bytes, and neither holds one |

Each row is of the port's `main`, not released, at the commit of the suite it pins. Every port's
`main` pins `5c1fb85`, a commit of the hub's `main` written to version 3 of the case format, and its
reader reads version 3, and asks the cases of `uuid-compact` and `uuid-braced` of its format with
the forms `COMPACT` and `BRACED`. The Java and the TypeScript each have a reader of their own. The
Python, the Go and the Rust read the suite with the reader that the ports of their language share,
and an adapter of each port's own. Version 3 marks three capabilities more: `write_options`, of the
456 `value` cases that hold an option, and `write_reasons` and `count`, which skip no case
(`conformance/cases/README.md`, The capabilities). Each port's write on its `main` takes both
options, and refuses with a constraint refusal whose constraint is data: `UuidConstraintException`
in the Java, `UuidConstraintError` in the TypeScript and the Python, `*ConstraintError` in the Go,
and `UuidParserError::Constraint` in the Rust. So no port declares any of the three. The suite at
the pin holds 5,061 cases. The readers of the Java, the TypeScript and the Python ask them all and
skip none; those of the Go and the Rust skip the 8 of `lone_surrogates`, and ask 5,053. A port whose
write takes no options, as each port's 1.0.0 write does, declares `write_options`, and skips those
456 cases; its write refuses nothing, and its parser has no write to ask again of a value refused.
No case holds a `count`. A port that moves its pin states its declarations here.

## Ones that change an answer

None.

## Ones that change no answer

- **The value is the host's type where there is one, and the port's own in TypeScript.**
  `java.util.UUID` and the `uuid.UUID` of Python and of Go are equal by value and hold any 128 bits,
  so the three ports answer with them and add what they lack: the static members of `Uuids` in Java,
  and functions over a `uuid.UUID` in Python and Go. The first two are immutable, and Go's is an
  array, which an assignment copies. Rust's standard library has no UUID type, and its port answers
  with the `uuid` crate's `Uuid`, the one dependency outside the ltr8 family that a port has.
  JavaScript has no UUID type: its
  `crypto.randomUUID` answers text. The TypeScript's `Uuid` is the lower-case text under a branded
  type that only `parseUuid` and `uuidFromBytes` produce in its 1.0.0, and a format's reads and
  `uuidFromBytes` on its `main`, so it is compared with `===`, is the key of a `Map` as it stands,
  and orders as a string in the order of its octets.
- **A port adds no name for what its host answers rightly**, so one question is a member of the
  library in one port and the host's in another. A test of the port holds each such answer.
  - The text is the host's in Java, Python, Go and Rust.
  - The 16 octets, and a UUID from them, are the host's in Python and Rust, and the library's in
    Java and TypeScript. In Go the octets are the host's, and a UUID from them is the library's
    `FromBytes`, since a conversion of 15 octets panics and one of 17 drops the last.
  - The order is the host's in Python, Go and Rust. `java.util.UUID.compareTo` compares the two
    halves as signed numbers, and a library cannot change it, so the Java's is a comparator,
    `Uuids.OCTET_ORDER`, and not the natural order.
  - The version is the host's in Python alone, whose `UUID.version` is `None` outside the IETF
    variant. `java.util.UUID.version()` and the crate's `get_version_num` answer in every variant,
    and Go's `uuid` answers none.
  - The all-zero and the all-one UUIDs are the host's in Go and Rust.
- **The exact time is of a type of each port's own choice, and each holds every one.** It is an
  `Instant` in Java, a count of milliseconds and one of nanoseconds in TypeScript, an `int` of
  nanoseconds in Python, a `time.Time` in Go and an `i128` of nanoseconds in Rust. Python's
  `datetime` is not used: it keeps six places of a second and ends at the year 9999. The Go has no
  name for the whole milliseconds, which are the `UnixMilli` of its `time.Time`.
- **What a text is differs, and with it what an index counts.** The Java and the TypeScript read a
  text, whose index counts UTF-16 units, and octets. The Python's 1.0.0 reads a `str` alone, and
  counts code points. Its `main`, not released, reads a `str`, whose index counts code points, and
  octets, whose index counts octets. The Go's 1.0.0 has one read of a text and of octets; its
  format on its `main`, not released, reads a `string`, and a `[]byte` by each read whose name ends
  in `Bytes`. The Rust has one read of a text and of octets. The Go and the Rust count bytes. Every
  character before a refusal's index is ASCII, so the number is the same in each.
- **A part of a larger text is read as each language reads one.** The Java takes `from` and `to`,
  and refuses a range that is not within the text. The Python takes `pos` and `endpos`, as its `re`
  does, and holds each to the text where it is outside it. In both an index counts from the start of
  the whole text. The Rust takes a slice, whose start an index counts from, and so does the Go's
  1.0.0. The Go's format on its `main`, not released, takes `from` and `to`, of a `string` or a
  `[]byte`, panics where the range is not within the text, and counts an index from the start of the
  whole text. The TypeScript's 1.0.0 has no read of a part. Its format on its `main`, not released,
  takes `from` and `to`, of a string or a `Uint8Array`, refuses with a `RangeError` a range that is
  not within the text, and counts an index from the start of the whole text.
- **Every port's `main` has a format in place of its parser.** Each format, not released, writes
  under the options its read takes, and refuses a UUID it refuses, as version 3 of the case format
  asks (`surface.md`, A format). Each port's 1.0.0 write takes no options. The pin of every port, of
  version 3, holds the cases that ask a write under options, and each reader asks them.
- **The halves of a UUID are unsigned in the TypeScript, the Python, the Go and the Rust.** The
  Java's are signed `long`s. The `most` and `least` that the TypeScript's format's `readValue` hands
  and its `writeParts` takes, on its `main`, not released, are each a `bigint` from 0 to 2^64 - 1.
  A half outside that range is a `RangeError` of `writeParts`, and `isWritableParts` answers `false`
  of it. The choice is the port's, and the manager settled it. The `most` and `least` that the
  Python's format's `read_value` hands and its `write_value` takes, on its `main`, not released, are
  each an `int` from 0 to 2^64 - 1. A half outside that range is a `ValueError` of `write_value`,
  and `is_writable_value` answers `False` of it. The Go's `ParseValue` hands and its `AppendHalves`
  takes each half as a `uint64`, and the Rust's `read_value` hands and its `write_parts` takes each
  as a `u64`, so no half of theirs is out of range.
- **The TypeScript's format writes no octets.** Each of its writes answers a `string`, where the
  Java's writes into a `byte[]` at an offset as well. The choice is the port's, and the manager
  settled it. Nor does the Python's, on its `main`, not released: each of its writes answers a
  `str`. The Go's format appends to a `[]byte` and answers the longer slice. The Rust's appends to
  a `String` or a `Vec<u8>`, its `Sink`, and only under the Cargo feature `alloc`, which is on by
  default; without it the Rust has every read and check, and none of the format's writes.
- **No format has an option for the case of the digits it writes.** The hub states none, so each
  port's format writes lower case under every option. The TypeScript's choice is the port's, and
  the manager settled it.
- **The Rust's constraint refusal carries the variant and the version bits.** On its `main`, not
  released, `UuidParserError::Constraint` holds the `constraint`, the UUID's `variant`, and
  `version_bits`, the four bits of its version field, 0 to 15, whatever the variant, from a read and
  from each write. Its message names neither. Its format takes no refusal of a caller's: a caller
  maps the error. The Java's, the TypeScript's, the Python's and the Go's own constraint refusals
  hold the constraint alone, and their formats hand the variant and the four version bits to a
  caller's refusal. No case states them. The contract's What a refusal carries
  (`conformance/cases/README.md`, Judging a case) lets a port's own refusal carry a UUID's variant
  and version bits, as facts of the value the constraint judged and not characters of the input.
  The Rust's is kept, as the manager recommended in ltr8-io/ltr8-io-standards#118.
- **The Rust's syntax refusal carries the form.** On its `main`, not released,
  `UuidParserError::Syntax` holds the `reason`, the `index`, and `form`, the form of the format that
  refused the text, since its format takes no refusal of a caller's. The Java's, the TypeScript's,
  the Python's and the Go's formats hand a caller's refusal the format, which answers its form, and
  their own syntax refusals hold the reason and the index alone. No case states the form of a
  refusal: a case's format names it. The contract's What a refusal carries
  (`conformance/cases/README.md`, Judging a case) lets a port's own refusal carry the format's form.
- **What is octets is judged by the host's brand in the TypeScript.** On its `main`, not released,
  a read and `uuidFromBytes` take for a `Uint8Array` what the getter of
  `%TypedArray%.prototype[Symbol.toStringTag]` answers `'Uint8Array'` of: a `Buffer`, a subclass and
  a `Uint8Array` of another realm are octets, and a `DataView` or a typed array of another kind
  given `Uint8Array.prototype` is no text, a `TypeError` of a read and of `uuidFromBytes`, and
  `undefined` or `false` of a quiet read and `isValid`. Its 1.0.0 took none of another realm, and
  read a `Uint8ClampedArray`'s and a `Float64Array`'s elements as octets.
- **No host type holds less than the value.** Each port's UUID holds any 128 bits, so a write is
  asked of every value, and nothing is lost on the way.
- **Some entry points are not in every port**, and no answer of the suite needs one.
  - A refusal as data, with nothing raised: the Java's 1.0.0, the TypeScript's 1.0.0, the Go, whose
    `error` is it, and the Rust, whose `Result` holds it, have one. The Python's 1.0.0 raises a
    refusal, and has beside that a read that answers `None`. Its format on its `main`, not released,
    raises what its `read_refusal` answers, and its `try_read` answers `None`. The Java's format on
    its `main`, not released, raises what its `ReadRefusal` answers, and its `tryRead…` answers
    empty; the TypeScript's on its `main` raises what its `readRefusal` answers, and its `tryRead…`
    answers `undefined`. The Go's format on its `main` returns what its `ReadRefusal` answers, and
    its `TryParse…` answers `false`; the Rust's returns its own `UuidParserError`, and its
    `try_read…` answers `None`.
  - The judgement of a UUID already read by a parser's options, `violation`: the Java's 1.0.0 and
    the TypeScript's 1.0.0 have one. The Java's and the TypeScript's formats on their `main` answer
    whether a write of it would succeed, `isWritable`, and no constraint, and so do the Python's,
    `is_writable`, the Go's, `Writable`, and the Rust's, `is_writable`.
  - What a parser's options are: the Go's 1.0.0 and the Rust's 1.0.0 have no name for it. Their
    formats on their `main` answer them: the Go's `Variants()` and `Versions()`, each a slice and
    whether the option is set, and the Rust's `variants()` and `versions()`, each an `Option` of a
    slice.
  - Options judged without a format, a call for each violation: the Java and the TypeScript have
    one. The Python's constructor, the Go's `NewFormat` and the Rust's `build` answer
    the first fault alone.
  - A refusal of a caller's, given to a format: the Rust's format takes none (above).
- **A version that no parser may list is refused where the language refuses it.** A version in the
  Rust is a `u8`, so a program that lists one below 0 or above 255 does not compile. Its `build`
  refuses one from 16 to 255, of a parser in its 1.0.0 and of a format on its `main`, as the other
  ports refuse any that is not 0 to 15.
