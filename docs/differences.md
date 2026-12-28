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
| Python     | none on its `main`, not released: its text is a `str` or octets, `bytes`, a `bytearray` or a `memoryview`, and it asks the 1,813 cases at its pin and skips none. Its 1.0.0 declares `octets`: its text is a `str`, and bytes are a `TypeError` |
| Go         | `lone_surrogates`: its text is bytes, and a lone surrogate has none in UTF-8 |
| Rust       | `lone_surrogates`: its text is UTF-8 or bytes, and neither holds one |

Each row is of the port at the commit of the suite it pins. The Python, the Go and the Rust pin the
hub's `v1.0.0`, which is written to version 2 of the case format. The Java's `main`, not released,
pins a commit of the hub's `main` written to version 3, and its reader reads version 3 alone. So
does the TypeScript's `main`, not released, at `0312434`, since ltr8-io/ltr8-uuid-typescript#20.
Version 3 marks three capabilities more: `write_options`, of the 152 `value` cases that hold an
option, and `write_reasons` and `count`, which skip no case (`conformance/cases/README.md`, The
capabilities). The Java's write on its `main` takes both options and refuses with
`UuidConstraintException`, whose `constraint()` is data, so it declares none of the three. The
TypeScript's write on its `main`, not released, takes both options too and refuses with
`UuidConstraintError`, whose `constraint` is data, so it declares none of the three either: its
reader asks the 1,974 cases at its pin and skips none. A port whose write takes no options, as each
port's 1.0.0 write does, declares `write_options`, and skips those 152 cases; its write refuses
nothing, and its parser has no write to ask again of a value refused. No case holds a `count`. A
port that moves its pin to version 3 states its declarations here.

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
  octets, whose index counts octets. The Go and the Rust have one read of a text and of octets, and
  count bytes. Every character before a refusal's index is ASCII, so the number is the same in each.
- **A part of a larger text is read as each language reads one.** The Java takes `from` and `to`,
  and refuses a range that is not within the text. The Python takes `pos` and `endpos`, as its `re`
  does, and holds each to the text where it is outside it. In both an index counts from the start of
  the whole text. The Go and the Rust take a slice, whose start an index counts from. The
  TypeScript's 1.0.0 has no read of a part. Its format on its `main`, not released, takes `from` and
  `to`, of a string or a `Uint8Array`, refuses with a `RangeError` a range that is not within the
  text, and counts an index from the start of the whole text.
- **The Java's, the TypeScript's and the Python's `main` have a format, and the Go's and the Rust's
  have parsers.** The Java's `UuidFormat`, the TypeScript's and the Python's write under the options
  their read takes, and refuse a UUID they refuse, as version 3 of the case format asks
  (`surface.md`, A format). The Go's and the Rust's writes take no options, and their formats are to
  come. No answer of the suite at a pin of version 2 needs a write under options. The TypeScript's
  pin, of version 3, holds the cases that do, and its reader asks them.
- **The halves of a UUID are unsigned in the TypeScript and the Python.** The `most` and `least`
  that the TypeScript's format's `readValue` hands and its `writeParts` takes, on its `main`, not
  released, are each a `bigint` from 0 to 2^64 - 1, where the Java's are signed `long`s. A half
  outside that range is a `RangeError` of `writeParts`, and `isWritableParts` answers `false` of it.
  The choice is the port's, and the manager settled it. The `most` and `least` that the Python's
  format's `read_value` hands and its `write_value` takes, on its `main`, not released, are each an
  `int` from 0 to 2^64 - 1. A half outside that range is a `ValueError` of `write_value`, and
  `is_writable_value` answers `False` of it.
- **The TypeScript's format writes no octets.** Each of its writes answers a `string`, where the
  Java's writes into a `byte[]` at an offset as well. The choice is the port's, and the manager
  settled it. Nor does the Python's, on its `main`, not released: each of its writes answers a
  `str`.
- **No format has an option for the case of the digits it writes.** The hub states none, so the
  Java's, the TypeScript's and the Python's formats each write lower case under every option. The
  TypeScript's choice is the port's, and the manager settled it.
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
    answers `undefined`.
  - The judgement of a UUID already read by a parser's options, `violation`: the Java's 1.0.0 and
    the TypeScript's 1.0.0 have one. The Java's and the TypeScript's formats on their `main` answer
    whether a write of it would succeed, `isWritable`, and no constraint, and so does the Python's,
    `is_writable`.
  - What a parser's options are: the Go and the Rust have no name for it.
- **A version that no parser may list is refused where the language refuses it.** A version in the
  Rust is a `u8`, so a program that lists one below 0 or above 255 does not compile. Its `build`
  refuses one from 16 to 255, as the other ports refuse any that is not 0 to 15.
