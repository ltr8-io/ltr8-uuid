# ltr8-uuid

A UUID is the Universally Unique Identifier of
[RFC 9562](https://www.rfc-editor.org/rfc/rfc9562): a value of 128 bits, written as 32 hexadecimal
digits in five groups, whose version says how it was made.

ltr8-uuid is one library for UUIDs in several languages, and every port answers alike. This
repository is the project's hub, and holds what the ports share and none of them owns: the issues,
the conformance suite and the versions, for every language. The documentation of the ltr8
libraries is published at https://ltr8.io.

Every port has released 1.0.0.

## What the library answers

The first version reads, writes and inspects a UUID, and makes none.

- **The value is the platform's own UUID type, where it has one built in**, and no new type is
  defined beside it. `java.util.UUID` is one, and the `uuid.UUID` of Python and of Go are others:
  each holds any 128 bits with nothing lost. An immutable type is preferred. Where the platform has
  none, as JavaScript has none, the port defines its own. Rust has none either, and its port takes
  the `uuid` crate's. The answers are the same in every port, and the type is each port's.
- **Three text forms are stated, each read and written by a format of its own**: `HYPHENATED`, the
  36 characters of RFC 9562, groups of 8, 4, 4, 4 and 12 hexadecimal digits separated by hyphens;
  `COMPACT`, the same 32 digits with no hyphen; and `BRACED`, the 36 characters inside `{` and `}`,
  the curly braced GUID string of Microsoft's
  [MS-DTYP](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-dtyp/222af2d3-5c00-4899-bc87-ed4c6515e80d)
  section 2.3.4.3. The digits are read in either case. A format reads its own form alone, so a
  braced format refuses a text with no braces, and every form refuses a `urn:uuid:` prefix. Each
  form bounds its text's length, so no option limits it: the first 37, 33 or 39 characters fix a
  refusal's verdict, reason and index, and a port may read the rest to state the text's length in
  code points. Every port's 1.0.0 reads and writes the 36 characters alone. `COMPACT` and `BRACED`
  are stated by the conformance suite, and every port's `main` holds them, in no release.
- **It is written back** in its format's form, in lower case, and converted to and from its 16
  octets. Its value is the same UUID whichever form it was read from. A form is of the text alone:
  the 16 octets are RFC 9562's, the most significant first, under every form, and a braced text does
  not make them the layout of [MS-DTYP] section 2.3.4.2, whose fields are little-endian.
- **A parser may admit some variants and versions alone**, and refuses a UUID of another, naming
  the option that refuses it. A list of variants or versions admits what it holds, so an empty one
  admits nothing and makes no parser.
- **It is inspected**: its variant, its version where the variant is the one RFC 9562 defines,
  and the time a version 1, 6 or 7 carries.
- **No UUID is generated**, of any version: the library has no clock, no source of randomness and
  no hashing.

[`docs/surface.md`](docs/surface.md) gives each question and its name in each language, and
[`docs/answers.md`](docs/answers.md) the answers a port could give differently and still seem
right: the order in which text is refused, and where RFC 9562 contradicts itself.

## The ports

| Port       | Repository                                                              | Package                                                                        | Released | Minimum runtime               |
| ---------- | ----------------------------------------------------------------------- | ------------------------------------------------------------------------------ | -------- | ----------------------------- |
| Java       | [ltr8-uuid-java](https://github.com/ltr8-io/ltr8-uuid-java)             | [`io.ltr8:ltr8-uuid`](https://central.sonatype.com/artifact/io.ltr8/ltr8-uuid) | 1.0.0    | Java 21                       |
| TypeScript | [ltr8-uuid-typescript](https://github.com/ltr8-io/ltr8-uuid-typescript) | [`@ltr8/uuid`](https://www.npmjs.com/package/@ltr8/uuid)                       | 1.0.0    | Node 24, or a current browser |
| Python     | [ltr8-uuid-python](https://github.com/ltr8-io/ltr8-uuid-python)         | [`ltr8-uuid`](https://pypi.org/project/ltr8-uuid/)                             | 1.0.0    | Python 3.11                   |
| Go         | [ltr8-uuid-go](https://github.com/ltr8-io/ltr8-uuid-go)                 | [`ltr8.io/uuid`](https://pkg.go.dev/ltr8.io/uuid)                              | 1.0.0    | Go 1.27                       |
| Rust       | [ltr8-uuid-rust](https://github.com/ltr8-io/ltr8-uuid-rust)             | [`ltr8-uuid`](https://crates.io/crates/ltr8-uuid)                              | 1.0.0    | Rust 1.85                     |

This table is the record of what is released, and is changed with each release. Each port's
README says how to install and use it.

## Versions

The ports agree on `MAJOR.MINOR`, and the patch is each port's own. Every port at `1.0.x` has the
same surface and gives the answers of the conformance suite at `1.0`, but for the differences
[`docs/differences.md`](docs/differences.md) lists, and a conformance run that passed between the
commits released. A minor or major version is released in every port together, and a port with
nothing to change still releases the number. A patch is one port's, and moves no other port's
number. A prerelease is a port's own, spelled as its ecosystem spells one, and claims no alignment
with the other ports. A new port joins at the current `MAJOR.MINOR`, at a patch of its own, normally
`.0` and higher where its registry already holds that number, once it passes the suite. The
conformance suite at project version `MAJOR.MINOR` is this repository at the tag `vMAJOR.MINOR.0`.
The table of the ports, above, records what each port has released.

The first project version is 1.0.0, and every port has released it. This repository is tagged
`v1.0.0` at `0e21886`.

## Conformance

The conformance suite is kept here, under [`conformance/`](conformance/README.md). It is what "the
ports agree" means. Its stated cases are written, in [`conformance/cases/`](conformance/cases/),
with the contract a port's reader is held to; the comparison of ports is not written yet.

## No port is the reference

RFC 9562 is. A port is right where it answers as the RFC says, and two ports that disagree are
settled by reading the RFC, never by which was written first or which is published. The suite
finds the disagreement; it does not say who is wrong.

## Reporting a problem

A report about any port, or about the project, is filed at
[ltr8-io/ltr8-uuid/issues](https://github.com/ltr8-io/ltr8-uuid/issues). The ports' own
repositories take no issues.

A useful report of a wrong answer holds the value, the question asked of it, what RFC 9562 says
should happen, what each port you tried did, and the version of each with the runtime it ran on. A
value on which two ports disagree is a report even when you cannot tell which one is wrong. A
place where the documentation is wrong, or a proposal, is filed the same way.

## Contributing

The ports must answer alike, so a change is made by the project across every port at once, from an
issue here. Pull requests from third parties are not accepted, in this repository or in any port:
you contribute by filing an issue. [CONTRIBUTING.md](CONTRIBUTING.md) says what to file and what
happens to it.

## Licence

Copyright (c) 2026, [Litterat Pty Ltd](https://litterat.io).

Apache License 2.0; see [LICENSE](LICENSE).
