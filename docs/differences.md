# Where the ports differ on purpose

A difference between two ports is a defect in one of them unless it is listed here. An entry says
what differs, why, and whether it changes an answer: one that does has a rule in the conformance
suite, named in the entry, so that the suite expects it and nothing else.

Three are listed, none of which changes an answer.

## Ones that change an answer

None.

## Ones that change no answer

- **The two 64-bit halves are the Java's alone.** `Uuid.mostSignificantBits()`,
  `leastSignificantBits()` and `Uuid.ofBits(long, long)` are the companion of its conversion to
  and from `java.util.UUID`, which holds a UUID that way. The question every port answers is the
  16 octets, and how a port stores the value is its own choice.
- **The value is a class in Java and text in TypeScript.** The TypeScript's `Uuid` is the
  lower-case text under a branded type that only `parseUuid` and `uuidFromBytes` produce.
  JavaScript's only immutable values with value equality are its primitives, so the value is
  compared with `===`, is the key of a `Map` as it stands, and orders as a string in the order of
  its octets. The Java's is a class with `equals`, `hashCode` and `compareTo`.
- **The TypeScript converts to no platform type.** JavaScript has no UUID type: its
  `crypto.randomUUID` answers text.
