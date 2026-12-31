# Adding a port

A port is the library in another language: the same questions, answered in that language's idiom.

A new port is written from this repository: the contract,
[`conformance/cases/README.md`](../conformance/cases/README.md), the cases beside it,
[`answers.md`](answers.md), [`surface.md`](surface.md) and [`differences.md`](differences.md). No
port is the reference, and no answer is taken from another port's code. A question that these do not
answer is an issue here, and is answered here for every port.

## Before any code

1. **An issue here, labelled `new port`.**
2. **What does the platform give?** List what the language's standard library already does with a
   UUID. Where it has a UUID type built in, that type is the port's value, and the port defines no
   new one: it parses strictly itself, answers with the platform's type, and adds what the type
   lacks as functions over it. An immutable type is preferred. Where the platform has none, or its
   type cannot hold any 128 bits with nothing lost, the port defines its own. List also where the
   platform's type reads text the RFC refuses, orders differently from the octets, or answers a
   version or a time that [`answers.md`](answers.md) does not: the port answers those questions
   itself. The library makes no UUID, so a port needs no clock, no random numbers and no hash. It is
   the port's first design decision and goes in its `CLAUDE.md`.
3. **How it refuses.** A read refuses with a typed error that carries a stable reason and an index,
   or the option broken. A language that raises has a typed exception, and one that does not returns
   the error: a `Result` in Rust, an `error` in Go. The reason, the index and the option are the
   contract between ports; the message is the port's own. Beside that read a port may have one that
   answers nothing where it refuses, and one that answers a boolean.
4. **What a text is**, and what an index counts: characters, code units or bytes. Every character
   before a refusal's index is ASCII, so the index is the same in each.
5. **The names**, in the language's idiom, as a column of [`surface.md`](surface.md). The
   questions are fixed; a method, a function, a builder or a record is the language's choice. A port
   need not have an entry point for every row, and an empty cell says that it has none. A column
   marked as a proposal is a start and not a ruling: the port changes it here where the language
   asks for another name.
6. **What it will not have**, and why, as entries of [`differences.md`](differences.md).

## The repository

`ltr8-io/ltr8-uuid-<language>`, its directory beside the others, with:

- a `CLAUDE.md` of its own: its build, the checks before a pull request, its conventions, its
  invariants each with the test that holds it, and its release steps. It says the port is managed
  from here. A worker on the port reads that and not this repository's.
- runtime dependencies of the ltr8 family alone, such as ltr8-unicode-units, which counts a
  refused text's length in code points. Rust is the exception: its port may depend on the `uuid`
  crate, for the value the language has no type for.
- a `README.md` with the siblings' sections, Issues and contributions and the Licence's copyright
  line among them, and a `CONTRIBUTING.md` that points here.
- the `LICENSE` every ltr8 repository carries, and a `NOTICE`.
- a `CHANGELOG.md`, of what each version changed for its users. It names no version until the owner
  has agreed one.
- CI on the oldest runtime the package admits and on the newest released line.

The repository is created with the siblings' settings, on the owner's word: public, Apache-2.0,
issues off, the creation of pull requests restricted to collaborators, and `main` protected so
that it takes only a pull request whose checks passed. Its package's issues URL is this
repository's.

## Joining the suite

The port has a test that reads every case of [`conformance/cases/`](../conformance/cases/) and asks
it of the library, its reader. [`conformance/cases/README.md`](../conformance/cases/README.md) is
all that its author needs.

- It reads the suite at a commit of this repository, pinned by its full SHA in the port. A script of
  the port fetches it, in CI as on a desk. A suite that was not fetched fails the test.
- It reads the version of the case format that the README's line states, 3, and refuses a suite of
  another version.
- It asks each case of its format's form: a case of `uuid` of the format of no form, one of
  `uuid-compact` of the format with the form `COMPACT`, and one of `uuid-braced` with the form
  `BRACED` (the README, The formats). No capability skips the cases of a form. A port whose format
  holds no form yet pins a commit of the suite from before those two formats were written, and
  moves its pin when its format holds them.
- It skips no case but those of a capability the port declares it lacks. The declaration is a row of
  [`differences.md`](differences.md), Capability declarations. `write_options` skips the `value`
  cases that hold an option, where the port's write takes none. `write_reasons` and `count` skip
  nothing: a port that declares `write_reasons` holds every refused write to the verdict alone,
  comparing no constraint or kind, and one that declares `count` compares no count, of which the
  suite holds none.
- It asks every write a case states, through every write and check of a write the port has, and the
  writes the contract's rules ask of other cases: the write of a text of every `input`, and the
  write again of a value read and refused for an option, which is refused for the same option.
- A wrong answer planted in a copy of the cases is shown to fail it. `ltr8cases.py plant --kind
  answer` makes the copy, and the README's section The tools has the command.
- Its own tests prove each comparison it makes, by a planted wrong answer of each kind in place of
  the port's, which it fails: the verdict, the reason, the index, the constraint, the kind of the
  refusal, the count, the bound where the port's refusal carries one, the value read, the text
  written, the check of a write, and a refused write that appends to its sink (the README, A
  reader's own tests). A comparison that no planted answer fails compares nothing. The suite holds
  no count and no refusal of this library carries a bound, so of those two a reader proves only
  what its port's refusal carries.
- The port's own tests hold what no case states:
  - 15 octets and 17 are no UUID, where the port makes one from octets of any number. A host's own
    conversion may drop the 17th and say nothing;
  - an option whose list holds what is no variant or no whole number, where the language lets a
    caller write it. A list that names a thing twice is stated by the suite (the README, The
    options);
  - a `form` that is none of the three, where the language lets a caller give one, refused when the
    format is made;
  - a read of a range of a larger text, where the port has one: what stands before and after the
    range changes no answer, and an index counts from the start that `surface.md` says;
  - an answer that is the host's own, such as the text or the order. The suite holds it through the
    reader, and a test names it, so that a host that changes it is found;
  - what a refusal is handed beyond the constraint, where the port hands a caller's refusal more,
    the variant and the four version bits found, or its own refusal carries them: that each is the
    value's, for a UUID of each variant and of a version listed and not, and, where a caller's
    refusal is handed them, that the library's own refusal holds nothing of the value. No case
    states them (the README, The options; `differences.md`).

A port is one of the ports when its reader passes every case it is asked, and every difference is
an entry of `differences.md`. The comparison of ports that
[`conformance/README.md`](../conformance/README.md) describes is not written, and a new port writes
no adapter for it.

## Joining the project

1. Its column in [`surface.md`](surface.md), as the port is and with no mark as a proposal; its row
   in `README.md`'s table and in each of `CLAUDE.md` and [`releasing.md`](releasing.md); and its
   option in the issue form.
2. A release candidate through a trusted publisher where the registry has one, with no token stored
   anywhere, approved by the owner. A Go module has no candidate: its tag is as public and as
   lasting as a release's.
3. The release that aligns it, on the owner's word: a patch of its own of the current `MAJOR.MINOR`,
   normally `.0` ([`releasing.md`](releasing.md)). The project version is released, so it joins
   that one.
