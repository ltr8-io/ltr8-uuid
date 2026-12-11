# The answers every port gives

RFC 9562 settles most answers. This page holds the ones a port could give differently and still
seem right: where a language's strings would change the answer, where the questions leave a
choice, and where the RFC contradicts itself. Each is a rule for every port, and each port states
it as an invariant in its `CLAUDE.md`, with the test that holds it.

## A refusal

The reason and the index of a refusal are the contract, the same in every port. The message is
each port's own, is for reading, and may change.

- **The characters are judged before the length.** A port judges each character from the first,
  and refuses at the first one out of place. It refuses for the length only when every character
  up to the 36th is as required: at the end of a shorter text, and at index 36, its 37th
  character, of a longer one. So `1-2-3-4-5` is refused for a digit at index 1, and text that
  starts with a brace or with `urn:uuid:` for a digit at index 0.

  Every character before the index is then ASCII, so the index is the same whether a language
  counts UTF-16 units, code points or octets. A port that judged the length first would not agree
  with the others: 35 ASCII characters and one outside the Basic Multilingual Plane are 37 units
  to one language and 36 characters to another.

- **A hyphen where a digit belongs is refused for the digit.** Anything but a hyphen at index 8,
  13, 18 or 23 is refused for the separator.
- **A digit is ASCII** `0` to `9`, `a` to `f` or `A` to `F`. A digit of another script, which a
  language's own conversion may take, is refused for the digit.

## Where RFC 9562 contradicts itself

- **The time of version 1.** Section 5.1 calls `time_high` "the least significant 12 bits" of the
  timestamp. The test vector of Appendix A.1 has the timestamp `0x1EC9414C232AB00` and
  `time_high` `0x1EC`, its most significant 12 bits, as the field's name says and as RFC 4122
  had it. A port follows the vector: the lowest 32 bits come first, then the middle 16, then the
  highest 12 after the version.
- **The variant of a first digit `0`.** Table 1 gives the range of the first variant as `1-7`, and
  says in the same row that it includes the Nil UUID, whose digit is `0`. Its bits are `0xxx`. A
  port answers that variant for `0` to `7`.

## What the version is

- The version is answered only in the variant RFC 9562 defines, and for no other variant, the
  Nil and the Max UUIDs among them. A version says how a UUID was made only within that variant:
  in another the same four bits are part of a layout the RFC does not define. A platform's own
  UUID type may answer them whatever the variant, as `java.util.UUID.version()` does, and so
  report a version the UUID does not have.
- Within that variant the field is answered as it is, 0 to 15, also where the RFC gives the value
  no meaning: 0, and 9 to 15.

## What the time is

- The time is answered for versions 1, 6 and 7 of the variant RFC 9562 defines, and for no other
  version and no other variant.
- It is read as UTC. Versions 1 and 6 count 100-nanosecond intervals from 1582-10-15T00:00:00Z,
  and version 7 counts milliseconds from 1970-01-01T00:00:00Z. Version 7 is read to the
  millisecond: a finer fraction its maker may have put in the bits after the version is not read.
- The time is answered three ways: the field as the RFC lays it out, in its own unit; the time
  exactly; and the time in whole milliseconds from 1970-01-01T00:00:00Z. Versions 1 and 6 count
  in units of 100 nanoseconds, finer than a millisecond, so their milliseconds are rounded toward
  the past: down for a time after 1970 and away from zero for one before it, so that a time and
  its milliseconds fall in the same millisecond. The RFC does not speak of milliseconds for them;
  this is the library's choice, and `choice-times` holds it.

## The order

A UUID is ordered by its 16 octets as unsigned numbers, the first most significant, which is the
order of its lower-case text. A platform's own UUID type may order otherwise: `java.util.UUID`
compares its two halves as signed numbers. A port whose value is such a type answers the order
with a comparison of its own, and never with the type's natural order.
