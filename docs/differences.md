# Where the ports differ on purpose

A difference between two ports is a defect in one of them unless it is listed here. An entry says
what differs, why, and whether it changes an answer: one that does has a rule in the conformance
suite, named in the entry, so that the suite expects it and nothing else.

One is listed. The Java's implementation is on a branch, and the TypeScript is not written.

## Ones that change an answer

None.

## Ones that change no answer

- **The two 64-bit halves are the Java's alone.** `Uuid.mostSignificantBits()`,
  `leastSignificantBits()` and `Uuid.ofBits(long, long)` are the companion of its conversion to
  and from `java.util.UUID`, which holds a UUID that way. The question every port answers is the
  16 octets, and how a port stores the value is its own choice.
