# Where the ports differ on purpose

A difference between two ports is a defect in one of them unless it is listed here. An entry says
what differs, why, and whether it changes an answer: one that does has a rule in the conformance
suite, named in the entry, so that the suite expects it and nothing else.

Four are listed, one of which changes an answer.

## Ones that change an answer

- **The Java port's constraint refusal names one refusal for a variant.** Its constraint is
  `VARIANT` for a UUID of a variant the `variants` option does not list, and for one of another
  variant than `IETF` where the `versions` option is set; `VERSION` for a version `versions` does
  not list. The suite names the option, and its reader tells the two refusals of a variant apart
  by the options, as the rule for one refusal of a variant says, in
  [`conformance/cases/README.md`](../conformance/cases/README.md), The options.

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
