# Where the ports differ on purpose

A difference between two ports is a defect in one of them unless it is listed here. An entry says
what differs, why, and whether it changes an answer: one that does has a rule in the conformance
suite, named in the entry, so that the suite expects it and nothing else.

Three are listed, and none changes an answer.

## Capability declarations

A port declares each capability of the suite it lacks, and its reader skips the cases that mark
it (`conformance/cases/README.md`, The capabilities).

| Port       | Declares it lacks |
| ---------- | ----------------- |
| Java       | none              |
| TypeScript | none              |

## Ones that change an answer

None.

## Ones that change no answer

- **The value is the JDK's type in Java and the port's own in TypeScript.** `java.util.UUID` is
  immutable, equal by value and holds any 128 bits, so the Java answers with it and adds what it
  lacks as the static members of `Uuids`. JavaScript has no UUID type: its `crypto.randomUUID`
  answers text. The TypeScript's `Uuid` is the lower-case text under a branded type that only
  `parseUuid` and `uuidFromBytes` produce, so it is compared with `===`, is the key of a `Map` as
  it stands, and orders as a string in the order of its octets.
- **The Java's order is a comparator and not the natural order.** `java.util.UUID.compareTo`
  compares the two halves as signed numbers, and a library cannot change it. The order by the
  octets is `Uuids.OCTET_ORDER`, which answers the question as every port does.
- **The Java adds no member for the text.** `UUID.toString()` answers it rightly, and a test of
  the port holds it to that. The version is the library's, `Uuids.version`: `UUID.version()`
  answers in every variant.
