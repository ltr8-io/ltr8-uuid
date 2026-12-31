# The questions, and what each port calls them

A port is the same questions in its language's idiom. This is the map: a row is a question,
stated without any language's words, and a column is a port's name for it. An empty cell says the
port has no such entry point. A name a port adds or changes is added or changed here in the same
change.

The questions are those of the first version, which the owner has ruled on: the library reads,
writes and inspects a UUID, and makes none. Before a port's first version its names are free;
after it, a rename is a major version.

The names are those of each port's 1.0.0. What goes with the names of the Python, the Go and the
Rust is below, under Beside the names. Every port's `main`, not released, reads and writes with a
format in place of its parser: the Java's since ltr8-io/ltr8-uuid-java#23, the TypeScript's since
ltr8-io/ltr8-uuid-typescript#19, the Python's since ltr8-io/ltr8-uuid-python#15, the Go's since
ltr8-io/ltr8-uuid-go#16, and the Rust's since ltr8-io/ltr8-uuid-rust#13. Their names are under
A format, below, and the other tables give their 1.0.0.

A name that is the platform's own is marked so: the port adds no member where its platform
already answers rightly, and holds that answer with a test.

## The value

| Question                                         | Java                                                    | TypeScript                                       | Python | Go | Rust |
| ------------------------------------------------ | ------------------------------------------------------- | ------------------------------------------------ | --- | --- | --- |
| A UUID                                           | `java.util.UUID`, the JDK's                             | `Uuid`, its lower-case text under a branded type | `uuid.UUID`, the standard library's | `uuid.UUID`, the standard library's | `Uuid`, the `uuid` crate's, exported with it |
| Its text, in lower case                          | `uuid.toString()`, the JDK's                            | the value itself                                 | `str(value)`, the standard library's | `id.String()`, the standard library's | `Display`, the crate's |
| Its text written from its two halves             | `Uuids.writeText(most, least, destination, offset)` into a `byte[]`, which answers the index after the text; `Uuids.writeText(most, least, builder)`, appended to a `StringBuilder` |                                                  | | | |
| Its 16 octets, and a UUID from them              | `Uuids.toBytes(uuid)`, `Uuids.ofBytes(octets)`          | `uuidToBytes(uuid)`, `uuidFromBytes(octets)`     | `value.bytes`, `uuid.UUID(bytes=octets)`, the standard library's | `id[:]`, the language's; `FromBytes(octets)`, and an `error` | `id.as_bytes()`, `Uuid::from_bytes(octets)`, `Uuid::from_slice(octets)`, the crate's |
| The same, in place at an offset                  | `Uuids.toBytes(uuid, destination, offset)`, `Uuids.ofBytes(octets, offset)` |                      | | | |
| The all-zero and the all-one UUIDs               | `Uuids.NIL`, `Uuids.MAX`                                | `NIL_UUID`, `MAX_UUID`                           | `NIL`, `MAX` | `uuid.Nil()`, `uuid.Max()`, the standard library's | `Uuid::nil()`, `Uuid::max()`, the crate's |
| Order by the octets as unsigned numbers          | `Uuids.OCTET_ORDER`, a `Comparator<UUID>`               | `compareUuids(a, b)`                             | `<`, the standard library's | `id.Compare(other)`, the standard library's | `Ord`, the crate's |
| Equality                                         | `equals`, `hashCode`, the JDK's                         | `===`                                            | `==`, `hash`, the standard library's | `==`, the language's | `Eq`, `Hash`, the crate's |

## Reading a text

| Question                                              | Java                                                       | TypeScript                                       | Python | Go | Rust |
| ----------------------------------------------------- | ---------------------------------------------------------- | ------------------------------------------------ | --- | --- | --- |
| A read that raises a refusal                          | `Uuids.parse(text)`                                        | `parseUuid(text)`                                | `parse_uuid(text)` | `Parse(text)`, and an `error` | `parse(text)`, a `Result` |
| A read that answers nothing where it refuses          | `Uuids.tryParse(text)` → `Optional<UUID>`                  | `tryParseUuid(text)` → `Uuid` or `undefined`     | `try_parse_uuid(text)`, which answers `None` | | `.ok()` of the `Result`, the language's |
| A read that answers whether the text is a UUID's      | `Uuids.isValid(text)`                                      | `isValidUuid(text)`                              | `is_valid_uuid(text)` | `Valid(text)` | `.is_ok()` of the `Result`, the language's |
| A read of the octets of a text                        | `Uuids.parse(octets, from, to)`, and its `tryParse` and `isValid` | `parseUuid(octets)`, and its `tryParseUuid` and `isValidUuid`, of a `Uint8Array` | | `Parse(string(octets))`: a `string` holds any octets | `parse(octets)`, the same read |
| A read of a range of a larger text                    | `Uuids.parse(text, from, to)`, and its `tryParse` and `isValid` |                                             | `pos` and `endpos` of every read, as the standard library's `re` takes them; an index counts from the whole text's start | a slice of the text, whose start an index counts from | a slice of the text or of its bytes, whose start an index counts from |
| Why and where a text is refused, answered without raising | a parser built with `Uuids.parser()…reading(value, refusal)`, with a `UuidRefusal` | `uuidRefusal(text)`, `parser.refusal(text)` → a `UuidRefusal`, frozen data, or `undefined` | | the `error` of every read | the `Err` of every read |
| The refusal that raises as `parse` does               | `UuidRefusal.throwing()`                                   |                                                  | | | |
| What makes the value, the caller's own | `UuidValue`, given to `Builder.reading` |                                  | | | |

## A parser of some variants and versions

| Question                                         | Java                                                                    | TypeScript                                              | Python | Go | Rust |
| ------------------------------------------------ | ----------------------------------------------------------------------- | ------------------------------------------------------- | --- | --- | --- |
| The making of a parser from options              | `Uuids.parser().variants(..).versions(..)` … `reading(value, refusal)` … `build()` → `UuidParser<T>` | `uuidParser({ variants, versions })` → `UuidParser`     | `UuidParser(variants=..., versions=...)`, each by keyword | `NewParser(ParserOptions{Variants: ..., Versions: ...})`, and an `error` | `UuidParser::builder().variants(&[..]).versions(&[..]).build()`, a `Result` |
| The parser of every UUID                         | `UuidParser.ANY`, a `UuidParser<UUID>`                                  | `uuidParser()`                                          | `UuidParser()` | `Parser{}`, the zero value | `UuidParser::ANY` |
| Its reads                                        | `parser.parse`, `tryParse` → `Optional<T>`, `isValid`, of text, a range and octets | `parser.parse`, `tryParse`, `isValid`, of a string and of octets | `parser.parse`, `parser.try_parse`, `parser.is_valid`, each with `pos` and `endpos` | `parser.Parse`, `parser.Valid` | `parser.parse`, of a text and of octets |
| The judgement of a value by the options          | `parser.violation(uuid)` → `Optional<Constraint>`                       | `parser.violation(uuid)` → a constraint or `undefined`  | | | |
| Its options                                      | `parser.variants()`, `parser.versions()`                                | `parser.options` → `{ variants, versions }`             | `parser.variants`, `parser.versions`, each a `frozenset` or `None` | | |
| Options judged without a parser                  | `builder.validate(refusal)`, a call of a `UuidOptionRefusal` for each violation | `uuidOptionViolations(options)` → a list of `UuidOptionViolation`: `rule`, a `UuidOptionRule`, `option`, a `UuidOption`, `other`, the option it conflicts with, `index`, the place in the list of a version out of range, and `message` | | | |
| Options no parser has                            | `IllegalArgumentException` from `build()`                               | `RangeError` from `uuidParser`                          | `ValueError`, or `TypeError` for a wrong type | the `error` of `NewParser` | `BuildError` from `build()` |

## What the bits mean

| Question                                          | Java                                                               | TypeScript                                                                 | Python | Go | Rust |
| ------------------------------------------------- | ------------------------------------------------------------------ | -------------------------------------------------------------------------- | --- | --- | --- |
| The variant                                       | `Uuids.variant(uuid)` → `UuidVariant`                              | `uuidVariant(uuid)` → one of four strings                                  | `uuid_variant(value)`, one of four strings, whose type is `Variant` | `VariantOf(id)`, a `Variant` | `variant(id)`, a `Variant` |
| The four variants                                 | `NCS_COMPATIBLE`, `IETF`, `MICROSOFT_COMPATIBLE`, `RESERVED_FUTURE` | the same four, as strings                                                 | the same four, as strings | `VariantNCSCompatible`, `VariantIETF`, `VariantMicrosoftCompatible`, `VariantReservedFuture`, whose text is the suite's | `NcsCompatible`, `Ietf`, `MicrosoftCompatible`, `ReservedFuture` |
| The version, 0 to 15, in the IETF variant alone   | `Uuids.version(uuid)` → `OptionalInt`, empty for any other variant | `uuidVersion(uuid)` → `number`, `undefined` for any other variant          | `value.version`, an `int` or `None`, the standard library's | `VersionOf(id)`, an `int` and whether there is one | `version(id)`, an `Option<u8>` |
| The timestamp field as the RFC lays it out        | `Uuids.timestampField(uuid)` → `OptionalLong`                      | `uuidTimestampField(uuid)` → `bigint` or `undefined`                       | `uuid_timestamp_field(value)`, an `int` or `None` | `TimestampField(id)`, an `int64` and whether there is one | `timestamp_field(id)`, an `Option<u64>` |
| The time, in whole milliseconds from 1970         | `Uuids.unixMillis(uuid)` → `OptionalLong`                          | `uuidEpochMilliseconds(uuid)` → `number` or `undefined`                    | `uuid_unix_millis(value)`, an `int` or `None` | `UnixMilli()` of the `time.Time` below, the standard library's | `unix_millis(id)`, an `Option<i64>` |
| The time, exactly                                 | `Uuids.timestampInstant(uuid)` → `Optional<Instant>`               | `uuidTimestamp(uuid)` → a `UuidTimestamp`, `{ epochMilliseconds, epochNanoseconds }`, or `undefined` | `uuid_unix_nanos(value)`, an `int` or `None` | `TimeOf(id)`, a `time.Time` in UTC and whether there is one | `unix_nanos(id)`, an `Option<i128>` |

The TypeScript's exact time is the two counts a `Date` and a `Temporal.Instant` are made from, a
number and a `bigint`, under `Temporal`'s own property names: a `Date` cannot hold 100
nanoseconds, and the oldest Node the port admits has no `Temporal`.

## A refusal

| Question                                      | Java                                                     | TypeScript                             | Python | Go | Rust |
| --------------------------------------------- | -------------------------------------------------------- | -------------------------------------- | --- | --- | --- |
| Text that is no UUID is refused               | `UuidSyntaxException`, an `IllegalArgumentException`     | `UuidSyntaxError`, a `SyntaxError`     | `UuidSyntaxError` | `*SyntaxError` | `UuidParserError::Syntax` |
| Why                                           | `exception.reason()` → `UuidSyntaxException.Reason`      | `error.reason`, one of three strings   | `error.reason`, whose type is `Reason` | `Reason` | `reason`, a `Reason` |
| The three reasons                             | `LENGTH`, `SEPARATOR`, `DIGIT`                           | the same three, as strings             | the same three, as strings | `ReasonLength`, `ReasonSeparator`, `ReasonDigit`, whose text is the suite's | `Length`, `Separator`, `Digit` |
| Where                                         | `exception.index()`                                      | `error.index`                          | `error.index` | `Index` | `index` |
| A UUID the options refuse                     | `UuidConstraintException`, an `IllegalArgumentException` | `UuidConstraintError`, a `RangeError`  | `UuidConstraintError` | `*ConstraintError` | `UuidParserError::Constraint` |
| Every refusal of a parse | `UuidParserException`, sealed and abstract, an `IllegalArgumentException`: a `UuidSyntaxException` or a `UuidConstraintException`, and no other; a `switch` over it needs no default | `UuidParserError`, the type `UuidSyntaxError \| UuidConstraintError`, and `isUuidParserError(e)`, a guard that stands for catching the base: `instanceof` narrows over the union, and a later minor version may add a kind, so a caller keeps a default arm | `UuidParserError`, a `ValueError`: a `UuidSyntaxError` or a `UuidConstraintError`, and no other | `ParserError`, an interface that `*SyntaxError` and `*ConstraintError` alone implement, the target of `errors.As`; a type switch over it has a `default` | `UuidParserError`, the enum of `Syntax` and `Constraint`, `#[non_exhaustive]`, so a `match` on it has an arm for the rest |
| Which option refused it                       | `exception.constraint()` → `VARIANTS` or `VERSIONS`      | `error.constraint`, `'VARIANTS'` or `'VERSIONS'` | `error.constraint`, `"VARIANTS"` or `"VERSIONS"`, whose type is `Constraint` | `Constraint`, whose text is the field's name: `Variants` or `Versions` | `constraint`, a `Constraint`: `Variants` or `Versions` |
| The UUID the options refused                  | none: the refusal holds no UUID                          | none                                   | none | none | none |
| A refusal answered without raising, as data   | the arguments of `UuidRefusal`'s `syntax` and `constraint`, both required; `UuidRefusal.of(syntax, constraint)` takes one function for each | `UuidSyntaxRefusal`, its reason a `UuidSyntaxReason`; `UuidConstraintRefusal`, its option a `UuidConstraint` | | | |
| Octets that are not 16                        | `IllegalArgumentException`                               | `RangeError`                           | `ValueError`, the standard library's | the `error` of `FromBytes` | the `Err` of `Uuid::from_slice`, the crate's |

Every refusal of a text names an index, a refusal for the length among them: the end of a text
shorter than 36 characters, and 36, the 37th character, of a longer one. The reason, the index and
the option are the same in every port, and the message is each port's own.
[`answers.md`](answers.md) gives the rules that make them so.

Either refusal is a `UuidParserError`, a `ValueError`, in the Python. In the Rust the two are the
members of one enum, `UuidParserError`. It and the enums of the reason and of the option are
`#[non_exhaustive]`, so a `match` on one has an arm for the rest. In the Go each is a type of its
own, a pointer that `errors.As` finds, and each is a `ParserError`, an interface the two alone
implement; the UUID beside an error is the zero value. A later version may add a kind of refusal, as
it may a reason, so a caller of the Python, the Go or the Rust keeps a default arm.

## A format

A format reads and writes under one set of options. Its write takes the options its read takes, and
judges a UUID as the read of the text it would write is judged: it refuses one the options refuse,
naming the option, `variants` judged first, and no index. Every 128 bits have a text, so no UUID is
refused for want of one, and no option bounds a length, so no refusal carries a count. The write
gives the one spelling, lower case, under every option. A refused write writes nothing, and the
check of a write answers true exactly where the write succeeds
([`conformance/cases/README.md`](../conformance/cases/README.md), The options, A write).

| Question | Java, on its `main`, not released | TypeScript, on its `main`, not released | Python, on its `main`, not released | Go, on its `main`, not released | Rust, on its `main`, not released |
| --- | --- | --- | --- | --- | --- |
| The making of a format from options | `UuidFormat.builder().form(..).variants(..).versions(..)` … `build()` → `UuidFormat`; `UuidFormat.STANDARD`, the format of no option | `uuidFormat({ form, variants, versions, readRefusal, writeRefusal })` → `UuidFormat`, frozen; `STANDARD_UUID_FORMAT`, the format of no option | `UuidFormat(form=..., variants=..., versions=..., read_refusal=..., write_refusal=...)`, every option by keyword; `UuidFormat.STANDARD`, the format of no option | `NewFormat(Options{Form: ..., Variants: ..., Versions: ..., ReadRefusal: ..., WriteRefusal: ...})` → a `*Format`, and an `error`; `Standard`, the format of no option | `UuidFormat::builder().form(..).variants(&[..]).versions(&[..]).build()`, a `Result`, each `const`; `UuidFormat::STANDARD`, the format of no option |
| Its reads | `readUuid` → `UUID`, `readValue` with a `UuidValue`, `readString`, the text as given, each with a `tryRead…` → `Optional`, and `isValid`; of a text, a range and octets | `read` → `Uuid`, `readValue` with a `UuidValue`, `readString`, the text as given, each with a `tryRead…` → `undefined` where it refuses, and `isValid`; of a string or a `Uint8Array`, whole or `from` to `to`, an index into the whole text | `read` → `uuid.UUID`, `read_value(text, value)`, whose `value` is handed `most` and `least`, `read_str`, the text as given, each with a `try_…` → `None` where it refuses, and `is_valid`; of a `str` or octets, `bytes`, a `bytearray` or a `memoryview`, whole or from `pos` to `endpos`, an index into the whole text | `Parse` → `uuid.UUID`, `ParseValue(f, text, value)`, a function of the package, whose `value` is handed `most` and `least`, `ParseString`, the text as given, each with a `TryParse…` → `false` where it refuses, and `Valid`; each of a `string`, of a range of one, `…Range(text, from, to)`, and of a range of a `[]byte`, `…Bytes(text, from, to)`, an index into the whole text | `read` → `Uuid`, `read_value(text, value)`, whose `value` is handed `most` and `least`, `read_str`, the text as given and borrowed, each with a `try_…` → `None` where it refuses, and `is_valid`; of a `str` or octets, a range being a slice, whose start an index counts from |
| A write of a value under the options | `write(StringBuilder, UUID)`, `write(StringBuilder, most, least)`; `write(byte[], offset, UUID)`, `write(byte[], offset, most, least)`, which answer the index after the text | `write(uuid)`, `writeParts(most, least)`, each answering a `string`; no write into octets | `write(value)`, `write_value(most, least)`, each answering a `str`; no write into octets | `Append(dst, id)`, `AppendHalves(dst, most, least)`, which append to a `[]byte` and answer the longer slice | `write(sink, uuid)`, `write_parts(sink, most, least)`, which append to a `String` or a `Vec<u8>`, under the feature `alloc`, on by default |
| A write of a text | `write(StringBuilder, String)`, which appends it as given where `readString` reads it, and refuses it as the read does | `writeString(text)`, which answers it as given where `readString` reads it, and refuses it as the read does | `write_str(text)`, which answers it as given where `read_str` reads it, and refuses it as the read does | `AppendString(dst, text)`, which appends it as given where `ParseString` reads it, and refuses it as the read does | `write_str(sink, text)`, which appends it as given where `read_str` reads it, and refuses it as the read does |
| The check of a write | `isWritable(UUID)`, `isWritable(most, least)`, `isWritable(CharSequence)`, the last true exactly where `isValid` is | `isWritable(uuid)`, `isWritableParts(most, least)`, `isWritableString(text)`, the last true exactly where `isValid` is; each answers `false` for what is no value of its kind | `is_writable(value)`, `is_writable_value(most, least)`, `is_writable_str(text)`, the last true exactly where `is_valid` is; a wrong type is a `TypeError` of each, and a half out of range is `False` | `Writable(id)`, `WritableHalves(most, least)`, `WritableString(text)`, the last true exactly where `Valid` is | `is_writable(uuid)`, `is_writable_parts(most, least)`, `is_writable_str(text)`, the last true exactly where `is_valid` is |
| A write the options refuse | `UuidConstraintException`, `constraint()` → `VARIANTS` or `VERSIONS`, by default; or what the format's `UuidFormat.WriteRefusal` answers from its `constraint`, which is handed the library's lower-case spelling of the UUID in the format's form, the format, the constraint, and the variant and the four version bits found | `UuidConstraintError`, `constraint` → `'VARIANTS'` or `'VERSIONS'`, by default; or what the format's `UuidWriteRefusal` answers from its `constraint`, which is handed the library's lower-case spelling of the UUID in the format's form, the format, the constraint, and the variant and the four version bits found | `UuidConstraintError`, `constraint` → `'VARIANTS'` or `'VERSIONS'`, by default; or what the format's `UuidFormat.WriteRefusal` answers from its `constraint`, which is handed the library's lower-case spelling of the UUID in the format's form, the format, the constraint, and the variant and the four version bits found | `*ConstraintError`, `Constraint` → `ConstraintVariants` or `ConstraintVersions`, by default; or what the format's `WriteRefusal` answers from its `Constraint`, which is handed the library's lower-case spelling of the UUID in the format's form, the format, the constraint, and the variant and the four version bits found | `UuidParserError::Constraint`, whose `constraint` is `Variants` or `Versions`, and which holds the `variant` and the `version_bits` found; a caller maps the error, and the format takes no refusal of a caller's |
| A text written that is not of the form | `UuidSyntaxException`, by default; or what `WriteRefusal.syntax` answers | `UuidSyntaxError`, by default; or what `UuidWriteRefusal.syntax` answers | `UuidSyntaxError`, by default; or what `WriteRefusal.syntax` answers | `*SyntaxError`, by default; or what `WriteRefusal.Syntax` answers | `UuidParserError::Syntax` |
| What a read throws in place of a UUID | `UuidFormat.ReadRefusal`, given to `Builder.readRefusal`, whose `constraint` is handed the variant and the version found too | `UuidReadRefusal`, the option `readRefusal`, whose `constraint` is handed the variant and the version found too; the library's are `UUID_READ_REFUSAL` and `UUID_WRITE_REFUSAL` | `UuidFormat.ReadRefusal`, the keyword `read_refusal`, whose `constraint` is handed the variant and the version found too; the library's are `UuidFormat.DEFAULT_READ_REFUSAL` and `UuidFormat.DEFAULT_WRITE_REFUSAL` | `ReadRefusal`, the field of `Options`, whose `Constraint` is handed the variant and the version found too; a nil one is the library's errors | none: a read answers the library's `UuidParserError` |
| The form of the text it reads and writes | `UuidFormat.Form`: `HYPHENATED`, `COMPACT` or `BRACED`; `Builder.form(Form)`, `HYPHENATED` where it is not given, and a null is a `NullPointerException`; `format.form()`; `UuidFormat.COMPACT` and `UuidFormat.BRACED`, the formats of no other option | `UuidForm`: `'HYPHENATED'`, `'COMPACT'` or `'BRACED'`; the option `form`, `'HYPHENATED'` where it is not given, and any other value a `TypeError` of `uuidFormat`; `format.options.form`; `COMPACT_UUID_FORMAT` and `BRACED_UUID_FORMAT`, the formats of no other option | `Form`: `'hyphenated'`, `'compact'` or `'braced'`, in lower case; the keyword `form`, `'hyphenated'` where it is not given, and another `str` a `ValueError`, and what is no `str` a `TypeError`, of the constructor; `fmt.form`; `UuidFormat.COMPACT` and `UuidFormat.BRACED`, the formats of no other option | `Form`: `FormHyphenated`, the zero `Form`, `FormCompact` or `FormBraced`; the field `Form` of `Options`, and one that is none of the three an `error` of `NewFormat`; `f.Form()`; `StandardCompact` and `StandardBraced`, the formats of no other option | `Form`, `#[non_exhaustive]`: `Hyphenated`, the default, `Compact` or `Braced`; `UuidFormatBuilder::form`, `const`; `format.form()`; `UuidFormat::COMPACT` and `UuidFormat::BRACED`, the formats of no other option |
| Its options | `format.variants()`, `format.versions()`, each an `Optional` | `format.options`, frozen: `form`, and `variants` and `versions`, each list absent where it was not given | `fmt.variants`, `fmt.versions`, each a `frozenset`, or `None` where it was not given | `f.Variants()`, `f.Versions()`, each a slice of the caller's own and whether the option is set | `format.variants()`, `format.versions()`, each an `Option` of a slice: `None` of `variants` where it admits every variant, and of `versions` where it was not given |
| Options judged without a format | `builder.validate(refusal)`, a call of a `UuidOptionRefusal` for each violation | `uuidOptionViolations(options)` → a list of `UuidOptionViolation`; `uuidFormat` throws a `RangeError` at the first | none: the constructor raises a `ValueError`, or a `TypeError` for a wrong type or a refusal that lacks a method, at the first | none: `NewFormat` answers an `error` at the first | none: `build` answers a `BuildError` at the first |

Every port's format, on its `main`, not released, has the option `form`, whose values are
`HYPHENATED`, `COMPACT` and `BRACED`, which the Python spells in lower case, and `HYPHENATED` where
it is unset (ltr8-io/ltr8-uuid#62). The suite states the two forms beside the 36 characters as the
formats `uuid-compact` and `uuid-braced`
([`conformance/cases/README.md`](../conformance/cases/README.md), The formats), and every port's
`main` pins `5c1fb85`, which holds them. A format of a form reads its own form alone, and writes it
of a value, of the two halves, and into octets where it writes octets; its write of a text writes a
text of its form as given; its checks answer of a text of its form; and its accessor answers the
form in force. A value that is no form, which a host whose form is a string or a number can be
given, is refused when the format is made, and a null form in the Java when it is given to the
builder.

A caller's refusal is handed the format that refused, in the Java, the TypeScript, the Python and
the Go, and the format answers its form. The text a constraint's refusal is handed is of the
format's form. The Rust's format takes no refusal of a caller's, so its `UuidParserError::Syntax`
holds the form as a field, `form`, beside `reason` and `index`, and a caller who maps the error
learns from it the form the text was judged by. Its `UuidParserError::Constraint` holds no form
(`differences.md`).

On the TypeScript's `main`, `parseUuid`, `tryParseUuid`, `isValidUuid`, `uuidRefusal` and
`uuidParser`, with a parser's `refusal` and `violation`, are removed: they are its 1.0.0's, which
the other tables give, and its README's From 1.0 says what replaces each. On the Python's `main`,
`parse_uuid`, `try_parse_uuid`, `is_valid_uuid` and `UuidParser`, with a parser's `parse`,
`try_parse` and `is_valid`, are removed: they are its 1.0.0's, which the other tables give, and its
README's table of the calls of 1.0.0 says what replaces each. On the Go's `main`, `Parse` and
`Valid`, and `NewParser`, `Parser` with its `Parse` and `Valid`, and `ParserOptions`, are removed,
and its README's table, From 1.0.0, gives the call for each. On the Rust's `main`, `parse`, and
`UuidParser` and `UuidParserBuilder`, with `UuidParser::ANY`, `builder()` and `parse`, are removed,
and its README's From 1.0 gives the call for each.

The two halves of a UUID that a value function is handed and a write of halves takes are `most`, the
first 8 octets, and `least`, the last 8. The Java's are signed `long`s. The TypeScript's are each a
`bigint`, and the Python's each an `int`, from 0 to 2^64 - 1, unsigned. The Go's are each a
`uint64`, and the Rust's each a `u64` (`differences.md`).

The variant and the version found, which the Java, the TypeScript, the Python and the Go hand a
caller's refusal, are no part of a case: the case format has no key for them, and the library's own
refusal holds the constraint alone in those four. The Rust's format takes no refusal of a caller's,
and its own `UuidParserError::Constraint` holds them, as `variant` and `version_bits`
(`differences.md`). They are the value's own. Each port holds them by its own tests
(`docs/adding-a-port.md`). The contract's What a refusal carries (`conformance/cases/README.md`,
Judging a case) lets a port's own refusal carry them, and the format's form, which the Rust's
`UuidParserError::Syntax` holds.

A value function may not answer null, and a read through one never takes a null for a refusal
(`docs/project-model.md` of ltr8-io-standards, A format, The reads). The Java's `readValue` and
`tryReadValue`, of a text, a range and octets, throw a `NullPointerException` whose message is `the
value function answered null`. The TypeScript's `readValue` and `tryReadValue` throw a `TypeError`
for a function that answers `null` or `undefined`, and the Python's `read_value` and
`try_read_value` one for `None`. A text refused calls no function, and its quiet read answers
nothing. The Go and the Rust tell a value from a refusal by their types: the Go's `ParseValue`
answers a `nil` the function made with a `nil` error, and `TryParseValue` with `true`; the Rust's
`read_value` answers a `None` the function made as `Ok(None)`, and `try_read_value` as
`Some(None)`.

No refusal of this library is for a length. `LENGTH` is a reason of the form, which names an index,
and its message states the text's length, which the Python's gives in code points of a `str` and in
octets of octets. So the rule that every library's own refusal for a length carries its count beside
its bound asks nothing of a port here.

## What the host answers

The value is `uuid.UUID` of Python's standard library, `uuid.UUID` of Go's, which is new in Go 1.27,
and the `uuid` crate's `Uuid` in Rust, whose standard library has none. Each holds any 128 bits with
nothing lost.

A yes is an answer that was right for every accepted case of the suite, with Python 3.11, 3.14 and
3.15, Go 1.27.5, and the crate at 1.6.0, 1.26.1 and 1.29.3.

| Question | Python | Go | Rust |
| --- | --- | --- | --- |
| Reading a text | no: it takes braces, `urn:uuid:`, no hyphens, hyphens anywhere, and `0x` or `_` among the digits | no: it takes braces, `urn:uuid:` and no hyphens | no: the same three as Go |
| Writing it | yes | yes | yes |
| The order | yes | yes | yes |
| The variant | by strings of its own | none | by names of its own |
| The version | yes, and `None` outside the IETF variant | none | no: it answers one in every variant |
| The time | no: `time` answers a number in every variant and version | none | no: `get_timestamp` answers in every variant, and wrongly before 1970 |
| 16 octets to a UUID | yes: 15 and 17 are refused | no: a conversion of 15 panics, and one of 17 drops the last in silence | yes: 15 and 17 are refused |

## Beside the names

**The Python.** Its `main`, not released, holds a format in place of its parser
(ltr8-io/ltr8-uuid-python#15). Where its 1.0.0 differs, the bullet says so.

- A text is a `str`, or its octets in `bytes`, a `bytearray` or a `memoryview` of bytes, read in
  place. An index counts the code points of a `str` and the octets of octets. The port asks the
  cases of `octets`, and of a lone surrogate, since a `str` holds one. Its 1.0.0 reads a `str`
  alone: a `bytes` is a `TypeError`, and it declares that it lacks `octets`.
- What a text is, is told by its own type, and not by what its `__class__` claims. A subclass of
  `str`, `bytes` or `bytearray` is read as the built-in it is, and none of its methods is called,
  but `__release_buffer__`, which the host itself calls on a subclass from Python 3.12, and which
  cannot change the octets read.
- A UUID is written by the 128 bits it holds, made a plain `int`: no method of a subclass of
  `uuid.UUID`, nor of the `int` it holds, is called by a write, a check or a function of the value.
- A format's read, quiet read, write and check of a UUID are bare, `read`, `try_read`, `write` and
  `is_writable`, and the reads and writes of the halves and of the text as given keep a name for
  what they take, `read_value`, `write_value`, `read_str` and `write_str`.
- `pos` and `endpos` are passed by place or by name. A negative one is 0 and one past the text is
  its end, as `re` has it, so neither is out of range, however large. The whole part that they give
  has to be a UUID.
- A wrong type is a `TypeError` from every read, also from one that answers `None` or a boolean.
- An option is unset where it is `None`. An empty list is one that admits nothing, and is refused. A
  list is any iterable but a `str` or `bytes`. A variant that is none or a version that is not 0 to
  15 is a `ValueError`, and a value of another type a `TypeError`, a `bool` among them.
- The exact time is an `int` of nanoseconds. A `datetime` keeps six places of a second, where a
  version 1 has seven, and ends at the year 9999, where a version 7 goes to 10889.
- `NIL` and `MAX` are the port's own. `uuid.NIL` and `uuid.MAX` are new in Python 3.14, and the
  oldest that the port admits is 3.11.
- The names are imported from `ltr8.uuid`, of the package `ltr8-uuid`. `Reason`, `Constraint` and
  `Variant` are types to annotate with, each of its strings and no others, and so is `Octets`, of
  the octets a read takes, on its `main`.

**The Go.** Its `main`, not released, holds a format in place of its parser
(ltr8-io/ltr8-uuid-go#16). Where its 1.0.0 differs, the bullet says so.

- A text is a `string`, which holds any bytes, or a `[]byte`, and an index counts bytes. Each read
  of the format has a form of a `string`, one of a range of it, `…Range(text, from, to)`, and one of
  a range of a `[]byte`, `…Bytes(text, from, to)`, which judges the octets where they are and copies
  none. An index of a range counts from the start of the text given, and a range out of it panics.
  Its 1.0.0 has one read for a text and its octets, of a slice. The port asks the cases of `octets`,
  and declares that it lacks `lone_surrogates`.
- An option is unset where its slice is `nil`. One that is empty and not `nil` admits nothing, and
  is refused. A variant is a `string` type and a version an `int`, so a list may hold what is
  neither, and `NewFormat` refuses that too, as the 1.0.0's `NewParser` does. A format keeps none of
  the caller's slices.
- The `*Format` beside an `error` of `NewFormat` is nil, and the zero `Format` panics where it is
  used. In its 1.0.0 the zero value of a `Parser` admits every UUID, and is what stands beside the
  `error` of `NewParser`. Two formats cannot be compared with `==`, which does not compile; two
  `*Format` are equal where they are the same format.
- A value function of a read is a function of the package, `ParseValue(f, text, value)` and its
  forms, since a Go method takes no type parameter.
- The exact time is a `time.Time`, which holds every one. Its `UnixNano` does not: it is right from
  1678 to 2262 alone, so a reader of the suite works from `Unix` and `Nanosecond`. Its `UnixMilli`
  rounds toward the past, as the library does.
- The package is `uuids`, in the module `ltr8.io/uuid`. Its caller imports the
  standard library's `uuid` too, and of two packages named `uuid` one has to be renamed at each
  import. In its 1.0.0 `uuid.Parse` and `uuids.Parse` have one signature, so a name that lacks its
  `s` compiles, and takes the read that is not strict. On its `main` the strict read is a method of
  a format, as `uuids.Standard.Parse`.

**The Rust.** Its `main`, not released, holds a format in place of its parser
(ltr8-io/ltr8-uuid-rust#13). Where its 1.0.0 differs, the bullet says so.

- A text is anything that gives its bytes, a `str` or bytes that may be no UTF-8, and an index
  counts bytes. One read serves both. The port asks the cases of `octets`, and declares that it
  lacks `lone_surrogates`.
- An option is unset where the builder is not given it. An empty list is one that admits nothing,
  and is refused. A list is a slice, and one given twice replaces the first. A version is a `u8`,
  which cannot hold three that the suite refuses; the contract's section The options says what the
  reader does with them.
- The builder, its setters and `build` are `const`, so a format with options can be a `static`, as
  a parser can in its 1.0.0.
- A format takes no refusal of a caller's. A caller maps the `UuidParserError`, whose `Constraint`
  holds the `constraint`, the UUID's `variant` and its `version_bits`, the four bits of its version
  field, 0 to 15, whatever the variant. Its 1.0.0's `Constraint` holds the `constraint` alone.
- The exact time is an `i128` of nanoseconds. A version 7 goes past an `i64`.
- `Variant` is the library's, and not the crate's of the same name, whose names are RFC 4122's.
- The oldest crate is 1.6.0, the first whose `Uuid::max()` needs no flag, and the port asks for none
  of its features. The newest that says it builds on Rust 1.85 is 1.26.1, since 1.27.0 asks for
  1.89. The port's `Cargo.lock` keeps that one, and its CI tests the oldest and the newest too.
- The names are imported from `ltr8_uuid`, of the crate `ltr8-uuid`, which needs no standard
  library. Its writes and `Sink` need `alloc`, by the Cargo feature `alloc`, which is on by default.
  With `default-features = false` it needs no `alloc`, and has every read, check and accessor, and
  none of the format's writes. Its 1.0.0 needs neither the standard library nor `alloc`.

## What no port has

No UUID is generated, of any version. No port reads or writes a text of another form than the three:
the 36 characters, the 32 digits and the braced text (A format). Nor is a text with `urn:uuid:`
before it read or written in any form, nor the 36 characters inside `(` and `)`, and no form of
either is proposed (ltr8-io/ltr8-uuid#62).
