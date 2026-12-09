# The questions, and what each port calls them

A port is the same questions in its language's idiom. This is the map: a question in the first
column is asked of every port, under the name its row gives. A name a port adds or changes is
added or changed here in the same change.

The questions are those of the first version, which the owner has ruled on: the library reads,
writes and inspects a UUID, and makes none. Before a port's first version its names are free;
after it, a rename is a major version.

The names are those of each port's first implementation, and are confirmed here when it is merged
in the port's repository. The Java's is on a branch there. The TypeScript's is written inside the
TSON implementation it is extracted from.

A name that is the platform's own is marked so: the port adds no member where its platform
already answers rightly, and holds that answer with a test.

## The value

| Question                                         | Java                                           | TypeScript                                       |
| ------------------------------------------------ | ---------------------------------------------- | ------------------------------------------------ |
| A UUID                                           | `java.util.UUID`, the JDK's                    | `Uuid`, its lower-case text under a branded type |
| A UUID from its text, 8-4-4-4-12, in either case | `Uuids.parse(text)`                            | `parseUuid(text)`                                |
| Its text, in lower case                          | `uuid.toString()`, the JDK's                   | the value itself                                 |
| Its 16 octets, and a UUID from them              | `Uuids.toBytes(uuid)`, `Uuids.ofBytes(octets)` | `uuidToBytes(uuid)`, `uuidFromBytes(octets)`     |
| The all-zero and the all-one UUIDs               | `Uuids.NIL`, `Uuids.MAX`                       | `NIL_UUID`, `MAX_UUID`                           |
| Order by the octets as unsigned numbers          | `Uuids.OCTET_ORDER`, a `Comparator<UUID>`      | `compareUuids(a, b)`                             |
| Equality                                         | `equals`, `hashCode`, the JDK's                | `===`                                            |

## What the bits mean

| Question                                         | Java                                                                    | TypeScript                                                                                   |
| ------------------------------------------------ | ----------------------------------------------------------------------- | -------------------------------------------------------------------------------------------- |
| The variant                                      | `Uuids.variant(uuid)` → `UuidVariant`                                   | `uuidVariant(uuid)` → one of four strings                                                    |
| The four variants                                | `NCS_COMPATIBLE`, `RFC_9562`, `MICROSOFT_COMPATIBLE`, `RESERVED_FUTURE` | the same four, as strings                                                                    |
| The version, 0 to 15, in the RFC's variant alone | `Uuids.version(uuid)` → `OptionalInt`, empty for any other variant      | `uuidVersion(uuid)`                                                                          |
| The time of a version 1, 6 or 7                  | `Uuids.timestamp(uuid)` → `Optional<Instant>`, empty for any other      | `uuidTimestamp(uuid)` → `{ epochMilliseconds, epochNanoseconds }`, `undefined` for any other |

The TypeScript's `uuidVersion` is written to answer in every variant, and takes the rule of
[`answers.md`](answers.md) before it is merged in its port.

The TypeScript's time is the two counts a `Date` and a `Temporal.Instant` are made from, a number
and a `bigint`, under `Temporal`'s own property names: a `Date` cannot hold 100 nanoseconds, and
the oldest Node the port admits has no `Temporal`.

## A refusal

| Question                            | Java                                                 | TypeScript                           |
| ----------------------------------- | ---------------------------------------------------- | ------------------------------------ |
| Text that is no UUID is refused     | `UuidSyntaxException`, an `IllegalArgumentException` | `UuidSyntaxError`, a `SyntaxError`   |
| Why                                 | `exception.reason()` → `UuidSyntaxException.Reason`  | `error.reason`, one of three strings |
| The three reasons                   | `LENGTH`, `SEPARATOR`, `DIGIT`                       | the same three, as strings           |
| Where, `-1` for a refusal of length | `exception.index()`                                  | `error.index`                        |
| Octets that are not 16              | `IllegalArgumentException`                           | `RangeError`                         |

The reason and the index are the same in every port, and the message is each port's own.
[`answers.md`](answers.md) gives the rules that make them so.

## What no port has

No UUID is generated, of any version. No other text form is read or written: braces, `urn:uuid:`,
the 32 digits without hyphens.
