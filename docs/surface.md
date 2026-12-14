# The questions, and what each port calls them

A port is the same questions in its language's idiom. This is the map: a row is a question,
stated without any language's words, and a column is a port's name for it. An empty cell says the
port has no such entry point. A name a port adds or changes is added or changed here in the same
change.

The questions are those of the first version, which the owner has ruled on: the library reads,
writes and inspects a UUID, and makes none. Before a port's first version its names are free;
after it, a rename is a major version.

The names are those of each port's first implementation.

A name that is the platform's own is marked so: the port adds no member where its platform
already answers rightly, and holds that answer with a test.

## The value

| Question                                         | Java                                                    | TypeScript                                       |
| ------------------------------------------------ | ------------------------------------------------------- | ------------------------------------------------ |
| A UUID                                           | `java.util.UUID`, the JDK's                             | `Uuid`, its lower-case text under a branded type |
| Its text, in lower case                          | `uuid.toString()`, the JDK's                            | the value itself                                 |
| Its text written from its two halves             | `Uuids.writeText(most, least, destination)`             |                                                  |
| Its 16 octets, and a UUID from them              | `Uuids.toBytes(uuid)`, `Uuids.ofBytes(octets)`          | `uuidToBytes(uuid)`, `uuidFromBytes(octets)`     |
| The same, in place at an offset                  | `Uuids.toBytes(uuid, destination, offset)`, `Uuids.ofBytes(octets, offset)` |                      |
| The all-zero and the all-one UUIDs               | `Uuids.NIL`, `Uuids.MAX`                                | `NIL_UUID`, `MAX_UUID`                           |
| Order by the octets as unsigned numbers          | `Uuids.OCTET_ORDER`, a `Comparator<UUID>`               | `compareUuids(a, b)`                             |
| Equality                                         | `equals`, `hashCode`, the JDK's                         | `===`                                            |

## Reading a text

| Question                                              | Java                                                       | TypeScript                                       |
| ----------------------------------------------------- | ---------------------------------------------------------- | ------------------------------------------------ |
| A read that raises a refusal                          | `Uuids.parse(text)`                                        | `parseUuid(text)`                                |
| A read that answers nothing where it refuses          | `Uuids.tryParse(text)` → `Optional<UUID>`                  | `tryParseUuid(text)` → `Uuid` or `undefined`     |
| A read that answers whether the text is a UUID's      | `Uuids.isValid(text)`                                      | `isValidUuid(text)`                              |
| A read of the octets of a text                        | `Uuids.parse(octets, from, to)`, and its `tryParse` and `isValid` | `parseUuid(octets)`, and its `tryParseUuid` and `isValidUuid`, of a `Uint8Array` |
| A read of a range of a larger text                    | `Uuids.parse(text, from, to)`, and its `tryParse` and `isValid` |                                             |
| Why and where a text is refused, answered without raising | `Uuids.parse(text, value, refusal)` and `parser.reader(value, refusal)`, with a `UuidRefusal` | `uuidRefusal(text)`, `parser.refusal(text)` → a `UuidRefusal`, frozen data, or `undefined` |
| The refusal that raises as `parse` does               | `UuidRefusal.throwing()`                                   |                                                  |
| What makes the value, the caller's own; and the two bound once | `UuidValue`; `UuidReader`, its `read` of text, a range and octets |                                  |

## A parser of some variants and versions

| Question                                         | Java                                                                    | TypeScript                                              |
| ------------------------------------------------ | ----------------------------------------------------------------------- | ------------------------------------------------------- |
| The making of a parser from options              | `Uuids.parser().variants(..).versions(..).build()` → `UuidParser`       | `uuidParser({ variants, versions })` → `UuidParser`     |
| The parser of every UUID                         | `UuidParser.ANY`                                                        | `uuidParser()`                                          |
| Its reads                                        | `parser.parse`, `tryParse`, `isValid`, of text, a range and octets      | `parser.parse`, `tryParse`, `isValid`, of a string and of octets |
| The judgement of a value by the options          | `parser.violation(uuid)` → `Optional<Constraint>`                       | `parser.violation(uuid)` → a constraint or `undefined`  |
| Its options                                      | `parser.variants()`, `parser.versions()`                                | `parser.options` → `{ variants, versions }`             |
| Options judged without a parser                  | `builder.validate(refusal)`, a call of a `UuidOptionRefusal` for each violation | `uuidOptionViolations(options)` → a list of `UuidOptionViolation`: `rule`, a `UuidOptionRule`, `option`, a `UuidOption` |
| Options no parser has                            | `IllegalArgumentException` from `build()`                               | `RangeError` from `uuidParser`                          |

## What the bits mean

| Question                                          | Java                                                               | TypeScript                                                                 |
| ------------------------------------------------- | ------------------------------------------------------------------ | -------------------------------------------------------------------------- |
| The variant                                       | `Uuids.variant(uuid)` → `UuidVariant`                              | `uuidVariant(uuid)` → one of four strings                                  |
| The four variants                                 | `NCS_COMPATIBLE`, `IETF`, `MICROSOFT_COMPATIBLE`, `RESERVED_FUTURE` | the same four, as strings                                                 |
| The version, 0 to 15, in the IETF variant alone   | `Uuids.version(uuid)` → `OptionalInt`, empty for any other variant | `uuidVersion(uuid)` → `number`, `undefined` for any other variant          |
| The timestamp field as the RFC lays it out        | `Uuids.timestampField(uuid)` → `OptionalLong`                      | `uuidTimestampField(uuid)` → `bigint` or `undefined`                       |
| The time, in whole milliseconds from 1970         | `Uuids.unixMillis(uuid)` → `OptionalLong`                          | `uuidEpochMilliseconds(uuid)` → `number` or `undefined`                    |
| The time, exactly                                 | `Uuids.timestampInstant(uuid)` → `Optional<Instant>`               | `uuidTimestamp(uuid)` → a `UuidTimestamp`, `{ epochMilliseconds, epochNanoseconds }`, or `undefined` |

The TypeScript's exact time is the two counts a `Date` and a `Temporal.Instant` are made from, a
number and a `bigint`, under `Temporal`'s own property names: a `Date` cannot hold 100
nanoseconds, and the oldest Node the port admits has no `Temporal`.

## A refusal

| Question                                      | Java                                                     | TypeScript                             |
| --------------------------------------------- | -------------------------------------------------------- | -------------------------------------- |
| Text that is no UUID is refused               | `UuidSyntaxException`, an `IllegalArgumentException`     | `UuidSyntaxError`, a `SyntaxError`     |
| Why                                           | `exception.reason()` → `UuidSyntaxException.Reason`      | `error.reason`, one of three strings   |
| The three reasons                             | `LENGTH`, `SEPARATOR`, `DIGIT`                           | the same three, as strings             |
| Where                                         | `exception.index()`                                      | `error.index`                          |
| A UUID the options refuse                     | `UuidConstraintException`, an `IllegalArgumentException` | `UuidConstraintError`, a `RangeError`  |
| Which option refused it                       | `exception.constraint()` → `VARIANTS` or `VERSIONS`      | `error.constraint`, `'VARIANTS'` or `'VERSIONS'` |
| The UUID the options refused                  | `exception.uuid()`                                       | `error.uuid`                           |
| A refusal answered without raising, as data   | the arguments of `UuidRefusal`'s `syntax` and `constraint` | `UuidSyntaxRefusal`, its reason a `UuidSyntaxReason`; `UuidConstraintRefusal`, its option a `UuidConstraint` |
| Octets that are not 16                        | `IllegalArgumentException`                               | `RangeError`                           |

Every refusal of a text names an index, a refusal for the length among them: the end of a text
shorter than 36 characters, and 36, the 37th character, of a longer one. The reason, the index and
the option are the same in every port, and the message is each port's own.
[`answers.md`](answers.md) gives the rules that make them so.

## What no port has

No UUID is generated, of any version. No other text form is read or written: braces, `urn:uuid:`,
the 32 digits without hyphens.
