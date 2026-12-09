# The questions, and what each port calls them

A port is the same questions in its language's idiom. This is the map: a question in the first
column is asked of every port, under the name its row gives. A name a port adds or changes is
added or changed here in the same change.

The questions are those of the first version, which the owner has ruled on: the library reads,
writes and inspects a UUID, and makes none. Before a port's first version its names are free;
after it, a rename is a major version.

The Java's names are those of its first implementation, on a branch that is not merged, and are
confirmed here when it is. The TypeScript is not written.

## The value

| Question                                          | Java                                                                      | TypeScript |
| ------------------------------------------------- | ------------------------------------------------------------------------- | ---------- |
| A UUID, the library's own value                   | `Uuid`                                                                    |            |
| A UUID from its text, 8-4-4-4-12, in either case  | `Uuid.parse(text)`                                                        |            |
| Its text, in lower case                           | `uuid.toString()`                                                         |            |
| Its 16 octets, and a UUID from them               | `uuid.toBytes()`, `Uuid.ofBytes(octets)`                                  |            |
| To and from the platform's UUID type              | `uuid.toJavaUuid()`, `Uuid.fromJavaUuid(uuid)`                            |            |
| The all-zero and the all-one UUIDs                | `Uuid.NIL`, `Uuid.MAX`                                                    |            |
| Order by the octets as unsigned numbers; equality | `uuid.compareTo(other)`, `equals`, `hashCode`                             |            |

## What the bits mean

| Question                            | Java                                                                                         | TypeScript |
| ----------------------------------- | -------------------------------------------------------------------------------------------- | ---------- |
| The variant                         | `uuid.variant()` → `UuidVariant`                                                             |            |
| The four variants                   | `NCS_COMPATIBLE`, `RFC_9562`, `MICROSOFT_COMPATIBLE`, `RESERVED_FUTURE`                      |            |
| The version, 0 to 15                | `uuid.version()`                                                                             |            |
| The time of a version 1, 6 or 7     | `uuid.timestamp()` → `Optional<Instant>`, empty for any other                                |            |

## A refusal

| Question                            | Java                                                              | TypeScript |
| ----------------------------------- | ----------------------------------------------------------------- | ---------- |
| Text that is no UUID is refused     | `UuidSyntaxException`, an `IllegalArgumentException`              |            |
| Why                                 | `exception.reason()` → `UuidSyntaxException.Reason`               |            |
| The three reasons                   | `LENGTH`, `SEPARATOR`, `DIGIT`                                    |            |
| Where, `-1` for a refusal of length | `exception.index()`                                               |            |

The reason and the index are the same in every port, and the message is each port's own.
[`answers.md`](answers.md) gives the rules that make them so.

## What one port has

| Question                                    | Port | Name                                                                      |
| ------------------------------------------- | ---- | ------------------------------------------------------------------------- |
| Its two 64-bit halves, and a UUID from them | Java | `uuid.mostSignificantBits()`, `leastSignificantBits()`, `Uuid.ofBits(…)`  |

[`differences.md`](differences.md) says why.

## What no port has

No UUID is generated, of any version. No other text form is read or written: braces, `urn:uuid:`,
the 32 digits without hyphens.
