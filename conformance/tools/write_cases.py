"""Writes the suite's families into ``../cases/`` and its disputed cases into ``../disputed/``.

usage: write_cases.py [--check]

Every answer is computed twice, by two means that share no code. The verdict is a regular expression
of each format's form, written from RFC 9562 section 4 for ``uuid`` and from ``../cases/README.md``,
The formats, for ``uuid-compact`` and ``uuid-braced``, and the value, its variant, its version and
the version 1 time are Python's ``uuid.UUID``; the times of versions 6 and 7 are read from the
layouts of sections 5.6 and 5.7 here, apart from ``uuid``, and the instant by ``datetime``. The
reason and the index are this file's ``scan``, written from the rules ``../cases/README.md`` and
``../../docs/answers.md`` state. A case is written only where the two agree on the verdict and the
value; a disagreement stops the writer, since one of them is wrong.

A write is ``write_under``: the value spelled by ``uuid``, its text read back by the scan and the
form, which must give the value, and the value judged by the options as that read judges it. Every
accepted case's ``written`` is that write under the case's options, and the value of every text
refused for an option is written again under them and must be refused for the same one.

``--check`` writes nothing, and exits 1 if a file differs from what this script would write.
"""

from __future__ import annotations

import datetime
import random
import re
import sys
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import ltr8cases as lc  # noqa: E402

LENGTH = 36
SEPARATORS = (8, 13, 18, 23)
HEX = "0123456789abcdefABCDEF"
# RFC 9562 section 4: hexOctet = HEXDIG HEXDIG, the groups 4, 2, 2, 2 and 6 octets, "-" between.
FORM = re.compile(r"[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}")
# The three formats of the suite (../cases/README.md, The formats), each a form of one UUID's text:
# its places, a digit's as "x" and every other as the one character it takes, and its regular
# expression. RFC 9562 states the 36 characters of uuid alone; the other two are the README's.
PLACES = {
    "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
    "uuid-compact": "x" * 32,
    "uuid-braced": "{xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx}",
}
FORMS = {
    "uuid": FORM,
    "uuid-compact": re.compile(r"[0-9a-fA-F]{32}"),
    "uuid-braced": re.compile(r"\{" + FORM.pattern + r"\}"),
}
VARIANTS = {
    uuid.RESERVED_NCS: "NCS_COMPATIBLE",
    uuid.RFC_4122: "IETF",
    uuid.RESERVED_MICROSOFT: "MICROSOFT_COMPATIBLE",
    uuid.RESERVED_FUTURE: "RESERVED_FUTURE",
}
VARIANT_NAMES = ("NCS_COMPATIBLE", "IETF", "MICROSOFT_COMPATIBLE", "RESERVED_FUTURE")
GREGORIAN = datetime.datetime(1582, 10, 15, tzinfo=datetime.UTC)
UNIX = datetime.datetime(1970, 1, 1, tzinfo=datetime.UTC)
VALID = "f81d4fae-7dec-11d0-a765-00a0c91e6bf6"


def in_form(text: str, fmt: str) -> str:
    """A text of uuid's form, every character in place, spelled in the form of ``fmt``."""
    assert FORM.fullmatch(text), text
    if fmt == "uuid-compact":
        return text.replace("-", "")
    if fmt == "uuid-braced":
        return "{" + text + "}"
    return text


ORDINALS = {33: "33rd", 39: "39th"}


def family_of(fmt: str, name: str) -> str:
    """The family of ``fmt`` that ``name`` is of uuid: a family of a new format is named for it."""
    return name if fmt == "uuid" else f"{fmt}-{name}"


# The rules the README states, as a scan.


def scan(units: list[int], fmt: str = "uuid"):
    """The answer the README's rules give a text of ``units`` under ``fmt``, its code points or, for
    octets, its octets: ``("accepted", most, least)`` or ``("refused", reason, index)``. A place
    that holds no digit takes its one character, and any other is refused for ``SEPARATOR``."""
    places = PLACES[fmt]
    end = min(len(units), len(places))
    digits = []
    for i in range(end):
        c = units[i]
        if places[i] != "x":
            if c != ord(places[i]):
                return ("refused", "SEPARATOR", i)
            continue
        if c > 0x7F or chr(c) not in HEX:
            return ("refused", "DIGIT", i)
        digits.append(chr(c))
    if len(units) != len(places):
        return ("refused", "LENGTH", end)
    value = int("".join(digits), 16)
    return ("accepted", value >> 64, value & (2**64 - 1))


# The value, as Python's uuid module and the RFC's layouts give it.


def facts(most: int, least: int) -> dict:
    """The accepted value of the UUID of these halves: Python's ``uuid`` for the variant, the version
    and the version 1 time, the RFC's layouts for versions 6 and 7."""
    u = uuid.UUID(int=most << 64 | least)
    value = {"octets": u.bytes.hex(), "variant": VARIANTS[u.variant]}
    if u.version is not None:
        value["version"] = u.version
    field = None
    if u.version == 1:
        field = u.time
    elif u.version == 6:
        # Section 5.6: time_high, 32 bits, then time_mid, 16, then the version, then time_low, 12.
        field = (most >> 32) << 28 | (most >> 16 & 0xFFFF) << 12 | (most & 0xFFF)
    elif u.version == 7:
        # Section 5.7: unix_ts_ms, the first 48 bits.
        field = most >> 16
    if field is not None:
        value["timestamp"] = str(field)
        offset = int((UNIX - GREGORIAN).total_seconds())
        if u.version == 7:
            nanos = field * 1_000_000
            value["unix_millis"] = field
        else:
            nanos = (field - offset * 10_000_000) * 100
            value["unix_millis"] = field // 10_000 - offset * 1000
        assert value["unix_millis"] == nanos // 1_000_000
        # The instant again by datetime, to the microsecond it holds, from the field's own epoch,
        # where the time falls within datetime's years.
        epoch = UNIX if u.version == 7 else GREGORIAN
        micros = field * 1000 if u.version == 7 else field // 10
        try:
            again = epoch + datetime.timedelta(microseconds=micros)
        except OverflowError:
            again = None
        if again is not None:
            assert again == UNIX + datetime.timedelta(microseconds=nanos // 1000)
        value["instant"] = str(nanos)
    return value


def text_of(most: int, least: int, fmt: str = "uuid") -> str:
    """The UUID's text in the form of ``fmt``, by Python's ``uuid``: its ``str``, its ``hex``, or
    its ``str`` inside braces."""
    u = uuid.UUID(int=most << 64 | least)
    if fmt == "uuid-compact":
        return u.hex
    if fmt == "uuid-braced":
        return "{" + str(u) + "}"
    return str(u)


# Cases


class Writer:
    def __init__(self):
        self.families: list[lc.Family] = []
        self.disputed: dict[str, list[dict]] = {}
        self.counters: dict[str, int] = {}

    def family(self, name: str, about: str) -> list[dict]:
        cases: list[dict] = []
        self.families.append(lc.Family(name, about, cases))
        return cases

    def next_id(self, family: str, group: str) -> str:
        key = f"{family}.{group}"
        self.counters[key] = self.counters.get(key, 0) + 1
        return f"{key}.{self.counters[key]}"

    def read(
        self,
        cases,
        family: str,
        group: str,
        text=None,
        octets: bytes | None = None,
        options=None,
        fmt: str = "uuid",
    ):
        form = FORMS[fmt]
        if octets is not None:
            units = list(octets)
            verdict = None
            try:
                decoded = octets.decode("ascii")
                verdict = form.fullmatch(decoded)
            except UnicodeDecodeError:
                pass
        else:
            units = lc.code_points(text)
            verdict = form.fullmatch("".join(map(chr, units))) if not any(
                lc.is_surrogate(c) for c in units) else None  # fmt: skip
        answer = scan(units, fmt)
        if (verdict is not None) != (answer[0] == "accepted"):
            raise SystemExit(f"{text!r} {octets!r}: the scan answers {answer}, the form {verdict}")
        case = {"id": self.next_id(family, group), "format": fmt}
        if options:
            case["options"] = options
        if octets is not None:
            case["octets"] = octets.hex()
        else:
            case["input"] = lc.text(text)
        if answer[0] == "refused":
            case["refused"] = {"reason": answer[1], "index": answer[2]}
        else:
            most, least = answer[1], answer[2]
            if octets is None:
                assert uuid.UUID(verdict.group(0)).int == most << 64 | least
            value = facts(most, least)
            broken = constraint(options or {}, value)
            # The write of the value read, under all the case's options: the text written where
            # the read accepts, and the same constraint where the read refuses for one (Refused,
            # with a constraint, in the contract).
            again = write_under(most, least, options or {}, fmt)
            if broken:
                if again != ("constraint", broken, None):
                    raise SystemExit(f"{text!r}: refused for {broken}, and written again {again}")
                case["refused"] = {"constraint": broken}
            else:
                if again[0] != "written":
                    raise SystemExit(f"{text!r}: accepted, and its value written again {again}")
                case["accepted"] = value
                case["written"] = again[1]
        dispute = DISPUTES.get(case["id"])
        if dispute:
            case["dispute"] = dispute
            self.disputed.setdefault(family, []).append(case)
        else:
            cases.append(case)
        return case

    def write(
        self, cases, family: str, group: str, most: int, least: int, options=None, fmt="uuid"
    ):
        """A ``value`` case: the UUID of these halves written by the format ``fmt`` made with
        ``options``, answered by the rule of a write."""
        case = {"id": self.next_id(family, group), "format": fmt}
        if options:
            case["options"] = options
        case["value"] = {"octets": f"{most:016x}{least:016x}"}
        answer = write_under(most, least, options or {}, fmt)
        if answer[0] == "written":
            case["written"] = answer[1]
        else:
            case["refused"] = {"constraint": answer[1]}
        cases.append(case)
        return case


def constraint(options: dict, value: dict) -> str | None:
    """The option the README names as broken, judged in its order: variants, then versions."""
    if "variants" in options and value["variant"] not in options["variants"]:
        return "variants"
    if "versions" in options and value.get("version") not in options["versions"]:
        return "versions"
    return None


def write_under(most: int, least: int, options: dict, fmt: str = "uuid") -> tuple:
    """What the format ``fmt`` made with ``options`` writes for the UUID of these halves, by the
    rule of a write (The options, A write): ``("written", text)``, or ``("constraint", name, None)``
    for the option the value breaks. Every 128 bits have a text in every form, so no value is
    refused for a writer's reason; no option bounds a length, so no refusal holds a count. The value
    is judged as the read of the text it would write is judged, so the text is spelled first and
    read back."""
    if not builds(options):
        raise SystemExit(f"{options}: no parser is made with them, and nothing is written")
    text = text_of(most, least, fmt)
    # A write appends a text that the same parser reads back as the same value: by the scan, by
    # the form, and in the form's one spelling, lower case, whatever the options.
    if scan(lc.code_points(text), fmt) != ("accepted", most, least) or not FORMS[fmt].fullmatch(
        text
    ):
        raise SystemExit(f"{most:016x}{least:016x}: written {text!r}, which reads back otherwise")
    if text != text.lower() or len(text) != len(PLACES[fmt]):
        raise SystemExit(f"{most:016x}{least:016x}: written {text!r}, not the one spelling")
    broken = constraint(options, facts(most, least))
    return ("constraint", broken, None) if broken else ("written", text)


def builds(options: dict) -> bool:
    if any(options.get(name) == [] for name in ("variants", "versions")):
        return False
    versions = options.get("versions", [])
    if any(not 0 <= v <= 15 for v in versions):
        return False
    return not (versions and "variants" in options and "IETF" not in options["variants"])


# Ids of cases a port and the suite disagree on, each with what each side answers. Empty: no port
# disputes a case.
DISPUTES: dict[str, str] = {}


def families() -> tuple[list[lc.Family], list[lc.Family]]:
    w = Writer()
    rfc_examples(w)
    grammar(w)
    cases_of_digits(w)
    lengths(w)
    first_fault(w)
    beyond_ascii(w)
    octets(w)
    variants(w)
    versions(w)
    rfc_contradictions(w)
    choice_versions(w)
    times(w)
    choice_times(w)
    options(w)
    writes(w)
    module_tables(w)
    sampled(w)
    writing_options(w)
    # The two forms beside uuid's, each a format of its own: what the families above state of uuid
    # where it has a meaning, and each form's own refusals.
    for fmt in ("uuid-compact", "uuid-braced"):
        rfc_examples(w, fmt)
        grammar(w, fmt)
        cases_of_digits(w, fmt)
        lengths(w, fmt)
        first_fault(w, fmt)
        beyond_ascii(w, fmt)
        octets(w, fmt)
        variants(w, fmt)
        versions(w, fmt)
        options(w, fmt)
        writes(w, fmt)
        sampled(w, fmt)
        writing_options(w, fmt)
    disputed = [lc.Family(name, f"The cases of {name} on which a port and the suite disagree.", cases)
                for name, cases in w.disputed.items()]  # fmt: skip
    return w.families, disputed


def rfc_examples(w: Writer, fmt: str = "uuid") -> None:
    family = family_of(fmt, "rfc-examples")
    if fmt == "uuid":
        about = ("RFC 9562's examples and test vectors, the Nil and the Max UUIDs,"
                 " each read to its value, variant, version and time.")  # fmt: skip
    else:
        about = (f"RFC 9562's examples and test vectors, the Nil and the Max UUIDs, in the form of"
                 f" {fmt}, each read to the value, variant, version and time it has under uuid.")  # fmt: skip
    cases = w.family(family, about)
    # Section 4's example, Appendix A's test vectors for versions 1, 3, 4, 5, 6 and 7, Appendix B's
    # two of version 8, and sections 5.9 and 5.10's Nil and Max.
    for text in ["f81d4fae-7dec-11d0-a765-00a0c91e6bf6", "C232AB00-9414-11EC-B3C8-9F6BDECED846",
                 "5df41881-3aed-3515-88a7-2f4a814cf09e", "919108f7-52d1-4320-9bac-f847db4148a8",
                 "2ed6657d-e927-568b-95e1-2665a8aea6a2", "1EC9414C-232A-6B00-B3C8-9F6BDECED846",
                 "017F22E2-79B0-7CC3-98C4-DC0C0C07398F", "2489E9AD-2EE2-8E00-8EC9-32D5F69181C0",
                 "5c146b14-3c52-8afd-938a-375d0df1fbf6", "00000000-0000-0000-0000-000000000000",
                 "FFFFFFFF-FFFF-FFFF-FFFF-FFFFFFFFFFFF", "ffffffff-ffff-ffff-ffff-ffffffffffff",
                 "6ba7b810-9dad-11d1-80b4-00c04fd430c8", "6ba7b811-9dad-11d1-80b4-00c04fd430c8",
                 "6ba7b812-9dad-11d1-80b4-00c04fd430c8", "6ba7b814-9dad-11d1-80b4-00c04fd430c8"]:  # fmt: skip
        w.read(cases, family, "text", in_form(text, fmt), fmt=fmt)
    # The vectors' own derivations, held here to Python's uuid: versions 3 and 5 of the name
    # "www.example.com" in the DNS namespace (Appendix A.2 and A.4).
    assert (
        str(uuid.uuid3(uuid.NAMESPACE_DNS, "www.example.com"))
        == "5df41881-3aed-3515-88a7-2f4a814cf09e"
    )
    assert (
        str(uuid.uuid5(uuid.NAMESPACE_DNS, "www.example.com"))
        == "2ed6657d-e927-568b-95e1-2665a8aea6a2"
    )
    # Appendix A.1, A.5 and A.6 give the time 2022-02-22T19:22:22Z.
    for case in cases[1:6:4] + cases[6:7]:
        instant = int(case["accepted"]["instant"])
        assert UNIX + datetime.timedelta(microseconds=instant // 1000) == datetime.datetime(
            2022, 2, 22, 19, 22, 22, tzinfo=datetime.UTC), case  # fmt: skip


def grammar(w: Writer, fmt: str = "uuid") -> None:
    family = family_of(fmt, "grammar")
    about = {
        "uuid": "Each of the 36 places of the form given a character it does not take:"
        " a digit's place a hyphen and characters next to the digits' ranges, a hyphen's"
        " place a digit and other punctuation.",
        "uuid-compact": "Each of the 32 places of uuid-compact, every one a digit's, given a"
        " character it does not take: a hyphen, a brace and characters next to the digits' ranges.",
        "uuid-braced": "Each of the 38 places of uuid-braced given a character it does not take:"
        " a digit's place a hyphen, a brace and characters next to the digits' ranges, a hyphen's"
        " place a digit, a brace and other punctuation, a brace's place a digit, a hyphen, the"
        " other brace and other brackets.",
    }[fmt]
    cases = w.family(family, about)
    valid = in_form(VALID, fmt)
    for at, place in enumerate(PLACES[fmt]):
        if place == "-":
            wrong = ["0", "a", "F", "_", " ", "\u2010", "\u2212", "+", "."]
            if fmt == "uuid-braced":
                wrong += ["{", "}"]
        elif place == "{":
            wrong = ["0", "a", "F", "-", "}", "(", "[", "<", " ", "\x00"]
        elif place == "}":
            wrong = ["0", "a", "F", "-", "{", ")", "]", ">", " ", "\x00"]
        else:
            wrong = ["-", "g", "G", "/", ":", "@", "`", "[", "{", " ", "x", "\x00", "\x7f"]
        for c in wrong:
            w.read(cases, family, f"at-{at}", valid[:at] + c + valid[at + 1 :], fmt=fmt)


def cases_of_digits(w: Writer, fmt: str = "uuid") -> None:
    family = family_of(fmt, "digit-case")
    if fmt == "uuid":
        about = ("Every hexadecimal digit in each group, in lower case, upper case"
                 " and mixed, read to the same value and written in lower case.")  # fmt: skip
    else:
        about = (f"Every hexadecimal digit in each of uuid's groups, in the form of {fmt}, in lower"
                 " case, upper case and mixed, read to the same value and written in lower case.")  # fmt: skip
    cases = w.family(family, about)
    for d in "0123456789abcdef":
        for group in range(5):
            chars = list(VALID)
            spans = [(0, 8), (9, 13), (14, 18), (19, 23), (24, 36)]
            for i in range(*spans[group]):
                chars[i] = d
            text = "".join(chars)
            w.read(cases, family, "lower", in_form(text, fmt), fmt=fmt)
            if d.isalpha():
                w.read(cases, family, "upper", in_form(text.upper(), fmt), fmt=fmt)
    for text in ["F81D4FAE-7DEC-11D0-A765-00A0C91E6BF6", "F81d4FAE-7dEc-11D0-a765-00A0c91E6bF6",
                 "01234567-89AB-CDEF-ABCD-EF0123456789", "01234567-89ab-cdef-abcd-ef0123456789",
                 "aBcDeFaB-cDeF-aBcD-eFaB-cDeFaBcDeFaB"]:  # fmt: skip
        w.read(cases, family, "mixed", in_form(text, fmt), fmt=fmt)


def lengths(w: Writer, fmt: str = "uuid") -> None:
    family = family_of(fmt, "lengths")
    valid = in_form(VALID, fmt)
    n = len(valid)
    if fmt == "uuid":
        about = ("Every prefix of a UUID, refused at its end, and texts longer than 36"
                 " characters, refused at the 37th whatever follows.")  # fmt: skip
    else:
        about = (f"Every prefix of a UUID in the form of {fmt}, refused at its end, and texts"
                 f" longer than {n} characters, refused at the {ORDINALS[n + 1]} whatever follows.")  # fmt: skip
    cases = w.family(family, about)
    for end in range(n):
        w.read(cases, family, "short", valid[:end], fmt=fmt)
    for tail in ["0", "-", " ", "\n", "é", "\U0001f600", "00", valid, "}", "\x00"]:
        w.read(cases, family, "long", valid + tail, fmt=fmt)
    w.read(cases, family, "long", valid.upper() + valid.upper(), fmt=fmt)


def first_fault(w: Writer, fmt: str = "uuid") -> None:
    if fmt != "uuid":
        first_fault_of_form(w, fmt)
        return
    cases = w.family(
        "first-fault",
        "Texts with more than one fault, the characters judged from the first"
        " before the length, as docs/answers.md rules: forms other software writes among them.",
    )
    for text in ["1-2-3-4-5", "{" + VALID + "}", "urn:uuid:" + VALID, "URN:UUID:" + VALID,
                 "f81d4fae7dec11d0a76500a0c91e6bf6", " " + VALID, VALID + " ", "\t" + VALID,
                 "0x1d4fae-7dec-11d0-a765-00a0c91e6bf6", "(" + VALID + ")", "f81d4fa", "f81d4fae-7",
                 "f81d4fae--7dec-11d0-a765-00a0c91e6bf6", "f81d4fa-7dec-11d0-a765-00a0c91e6bf6",
                 "f81d4faee-7dec-11d0-a765-00a0c91e6bf6", "f81d4fae-7de-11d0-a765-00a0c91e6bf6",
                 "f81d4fae-7dec-11d0-a765-00a0c91e6bf66", "f81d4fae-7dec-11d0-a765-00a0c91e6b-f6",
                 "f81d4fae_7dec_11d0_a765_00a0c91e6bf6", "f81d4fae-7dec-11d0-a765-00a0c91e6bf",
                 "-" * 36, "0" * 36, "g" * 37, "", "-", "f81d4fae-7dec-11d0-a765", "f81d-4fae-7dec-11d0-a765-00a0c91e6bf",
                 "f81d4fae:7dec:11d0:a765:00a0c91e6bf6", "f81d4fae 7dec 11d0 a765 00a0c91e6bf6",
                 "f81d4fae-7dec-11d0-a765-00a0-c91e6bf6", "F81D4FAE-7DEC-11D0-A765-00A0C91E6BFG"]:  # fmt: skip
        w.read(cases, "first-fault", "text", text)
    host(w, cases, "first-fault", fmt)


def first_fault_of_form(w: Writer, fmt: str) -> None:
    family = family_of(fmt, "first-fault")
    compact, braced = in_form(VALID, "uuid-compact"), in_form(VALID, "uuid-braced")
    if fmt == "uuid-compact":
        about = ("Texts with more than one fault under uuid-compact, the characters judged from the"
                 " first before the length: the text of each other form, a urn:uuid: prefix and"
                 " parentheses among them, refused for a digit, since every place is a digit's.")  # fmt: skip
        # A hyphenated text, refused at its first hyphen, and a braced one at its brace; the URN
        # and the parenthesised text of each form; a space or a tab before it; a 0x prefix; texts
        # of a fault and then a wrong length. The prefixes and the longer texts are lengths'.
        texts = [VALID, braced, "urn:uuid:" + compact, "URN:UUID:" + compact, "urn:uuid:" + VALID,
                 "(" + compact + ")", "(" + VALID + ")", "{" + compact + "}", " " + compact,
                 "\t" + compact, "0x" + compact[2:], "0x" + compact, "-", "1-2-3-4-5", "-" * 32,
                 "0" * 33, "g" * 33, compact.upper()[:-1] + "G", VALID.replace("-", ":"),
                 VALID[:8] + VALID[9:], compact[:-1] + "}", compact[:16] + "-"]  # fmt: skip
    else:
        about = ("Texts with more than one fault under uuid-braced, the characters judged from the"
                 " first before the length: the text of each other form, a urn:uuid: prefix and"
                 " parentheses among them, and a fault of a brace, refused for a separator.")  # fmt: skip
        # The text of each other form, refused at its first character; the URN, braced or not, and
        # the parenthesised text; the rows of the issue's point 3 that grammar and lengths do not
        # hold: a 13th digit in the last group, and a digit short; braces doubled, swapped or of
        # another kind; a space inside them or before them. The prefixes and the longer texts are
        # lengths'.
        texts = [VALID, compact, "{" + compact + "}", "urn:uuid:" + VALID, "urn:uuid:" + braced,
                 "URN:UUID:" + braced, "(" + VALID + ")", "[" + VALID + "]", "}" + VALID + "{",
                 "{{" + VALID + "}}", "{" + VALID + "0}", "{" + VALID[:-1] + "}", " " + braced,
                 "{ " + VALID + "}", "{" + VALID + " }", "\t" + braced, "{}", "}",
                 "{" + "-" * 36 + "}", "{" + "0" * 36 + "}", "{" + VALID.replace("-", "_") + "}",
                 "{f81d4fae--7dec-11d0-a765-00a0c91e6bf6}", "{" + VALID.upper()[:-1] + "G}",
                 "{" + VALID + "-}", "{" + VALID[:23] + "}"]  # fmt: skip
    cases = w.family(family, about)
    for text in texts:
        w.read(cases, family, "text", text, fmt=fmt)
    host(w, cases, family, fmt)


def host(w: Writer, cases: list[dict], family: str, fmt: str) -> None:
    """The group host of a first-fault family: what a host's own conversion of hexadecimal digits
    may take, a sign and an underscore, in a digit's place, which a port that reads a run of digits
    with its host's parser would admit."""
    places = PLACES[fmt]
    first, last = places.index("x"), places.rindex("x")
    valid = in_form(VALID, fmt)
    # A sign and an underscore at the first digit and the last, an underscore inside the first
    # group, and a sign before the whole form.
    for c in "+_":
        for at in (first, last):
            w.read(cases, family, "host", valid[:at] + c + valid[at + 1 :], fmt=fmt)
    w.read(cases, family, "host", valid[: first + 4] + "_" + valid[first + 5 :], fmt=fmt)
    w.read(cases, family, "host", valid[:first] + "+" + valid[first:], fmt=fmt)
    w.read(cases, family, "host", valid[:first] + "-" + valid[first:], fmt=fmt)
    # Under uuid-compact, the 36 characters with an underscore for each hyphen; the braced text of
    # them is in uuid-braced's list, and uuid's own in its list.
    if fmt == "uuid-compact":
        w.read(cases, family, "host", VALID.replace("-", "_"), fmt=fmt)
    # A sign at the first digit of each group after the first, where a port that reads each group
    # with its host's parser would admit one: the groups of uuid's layout, counted in the form's
    # text, so that under uuid-compact they are the slices of 8, 4, 4, 4 and 12 digits.
    hyphenated = PLACES["uuid"]
    for start in range(1, len(hyphenated)):
        if hyphenated[start] == "x" and hyphenated[start - 1] == "-":
            # The hyphens before it, which uuid-compact drops.
            dropped = hyphenated[:start].count("-") if fmt == "uuid-compact" else 0
            at = first + start - dropped
            w.read(cases, family, "host", valid[:at] + "+" + valid[at + 1 :], fmt=fmt)


def beyond_ascii(w: Writer, fmt: str = "uuid") -> None:
    if fmt != "uuid":
        beyond_ascii_of_form(w, fmt)
        return
    cases = w.family(
        "beyond-ascii",
        "Characters beyond ASCII in a digit's place and a hyphen's: digits and"
        " hyphens of other scripts, and characters beyond the Basic Multilingual Plane.",
    )
    others = [0xFF11, 0x0661, 0xFF41, 0x00B9, 0x1D7CF, 0x2010, 0x2011, 0x2212, 0xFE63, 0xFF0D, 0x00E9,
              0x00A0, 0xFEFF, 0x1F600, 0x10FFFF]  # fmt: skip
    for c in others:
        for at in (0, 7, 8, 9, 23, 24, 34, 35):
            w.read(cases, "beyond-ascii", f"at-{at}", VALID[:at] + chr(c) + VALID[at + 1 :])
        w.read(cases, "beyond-ascii", "before", chr(c) + VALID)
    for text in ["f81d4fae-7dec-11d0-a765-00a0c91e6b\U0001d7cf", "f81d4fae-7dec-11d0-a765-00a0c91e6\U0001d7cf",
                 "f81d4fae-7dec-11d0-a765-00a0c91e6bf\u0661", "f81d4fae-7dec-11d0-\uff41765-00a0c91e6bf6"]:  # fmt: skip
        w.read(cases, "beyond-ascii", "module", text)
    # A lone surrogate where a digit belongs, which a port whose strings cannot hold one skips.
    for at in (0, 35):
        cps = [ord(c) for c in VALID]
        cps[at] = 0xD800
        w.read(cases, "beyond-ascii", "surrogate", cps)


def beyond_ascii_of_form(w: Writer, fmt: str) -> None:
    family = family_of(fmt, "beyond-ascii")
    if fmt == "uuid-compact":
        about = ("Characters beyond ASCII in a digit's place of uuid-compact, every place being a"
                 " digit's: digits and hyphens of other scripts, and characters beyond the Basic"
                 " Multilingual Plane.")  # fmt: skip
        places, surrogates = (0, 8, 16, 31), (0, 31)
    else:
        about = ("Characters beyond ASCII in a digit's place, a hyphen's and a brace's of"
                 " uuid-braced: digits, hyphens and brackets of other scripts, and characters beyond"
                 " the Basic Multilingual Plane.")  # fmt: skip
        places, surrogates = (0, 1, 9, 36, 37), (0, 1, 36, 37)
    cases = w.family(family, about)
    valid = in_form(VALID, fmt)
    # uuid's characters, and for the braces' places a fullwidth brace of each kind.
    others = [0xFF11, 0x0661, 0xFF41, 0x00B9, 0x1D7CF, 0x2010, 0x2011, 0x2212, 0xFE63, 0xFF0D, 0x00E9,
              0x00A0, 0xFEFF, 0x1F600, 0x10FFFF]  # fmt: skip
    if fmt == "uuid-braced":
        others += [0xFF5B, 0xFF5D]
    for c in others:
        for at in places:
            w.read(cases, family, f"at-{at}", valid[:at] + chr(c) + valid[at + 1 :], fmt=fmt)
        w.read(cases, family, "before", chr(c) + valid, fmt=fmt)
    # uuid's texts of its module group, a digit of another script in the last places and inside.
    for text in ["f81d4fae-7dec-11d0-a765-00a0c91e6b\U0001d7cf", "f81d4fae-7dec-11d0-a765-00a0c91e6\U0001d7cf",
                 "f81d4fae-7dec-11d0-a765-00a0c91e6bf\u0661", "f81d4fae-7dec-11d0-\uff41765-00a0c91e6bf6"]:  # fmt: skip
        spelled = text.replace("-", "") if fmt == "uuid-compact" else "{" + text + "}"
        w.read(cases, family, "module", spelled, fmt=fmt)
    # A lone surrogate at the first and last places, and under uuid-braced at its first and last
    # digits too, which a port whose strings cannot hold one skips.
    for at in surrogates:
        cps = [ord(c) for c in valid]
        cps[at] = 0xD800
        w.read(cases, family, "surrogate", cps, fmt=fmt)


def octets(w: Writer, fmt: str = "uuid") -> None:
    family = family_of(fmt, "octets")
    if fmt == "uuid":
        about = ("Octets that are no UTF-8 of a text, read as a UUID's text: an octet beyond"
                 " ASCII is never a digit nor a hyphen, wherever it stands.")  # fmt: skip
    else:
        about = (f"Octets that are no UTF-8 of a text, read as a UUID's text under {fmt}: an octet"
                 " beyond ASCII is never a digit, a hyphen nor a brace, wherever it stands.")  # fmt: skip
    cases = w.family(family, about)
    base = in_form(VALID, fmt).encode("ascii")
    size = len(base)
    # A digit's place at each end and inside, a hyphen's, and a brace's at each end.
    places = {"uuid": (0, 8, 19, 35), "uuid-compact": (0, 8, 16, 31),
              "uuid-braced": (0, 1, 9, 36, 37)}[fmt]  # fmt: skip
    for bad in [b"\xff", b"\x80", b"\xc0\xad", b"\xc0\xb0", b"\xe2\x80", b"\xed\xa0\x80", b"\xf8"]:
        for at in places:
            data = base[:at] + bad + base[at + len(bad) :]
            if len(data) > size:
                data = base[:at] + bad
            w.read(cases, family, f"at-{at}", octets=data, fmt=fmt)
        w.read(cases, family, "after", octets=base + bad, fmt=fmt)
        w.read(cases, family, "short", octets=base[:20] + bad, fmt=fmt)

    def add(group: str, *texts: bytes, options=None) -> None:
        for text in texts:
            w.read(cases, family, group, octets=text, options=options, fmt=fmt)

    # An octet that continues no character, in place of each and before each: a count of characters
    # passes over it, so that the second would be of the form's length.
    for at in range(size):
        add("placed", base[:at] + b"\xbf" + base[at + 1 :])
    for at in range(size):
        add("added", base[:at] + b"\x80" + base[at:])
    add("alone", b"\x80", b"\xff", b"\xc3", b"\xe2\x82", b"\xf0\x9f\x98")
    add("alone", b"\xbf" * size, b"\xbf" * (size + 1), b"\xff" * size, b"\xc3" * size)
    # One that begins a character and is not continued to its end, where the text ends.
    for cut in [b"\xc3", b"\xe2\x82", b"\xf0\x9f\x98"]:
        add("cut", base[:8] + cut, base[: size - len(cut)] + cut, base + cut)
    # A whole character beyond ASCII beside a fault, in texts of as many octets as the form has
    # places and of as many characters.
    for whole in ("\u00e9".encode(), "\U0001f600".encode()):
        n = len(whole)
        add("whole", whole + b"\xbf" + base[n + 1 :], whole + b"\xbf" + base[1:])
        add("whole", b"\xbf" + whole + base[n + 1 :], base[:8] + whole + b"\xff" + base[9:])
        add("whole", base[: size - 1 - n] + whole + b"\xbf", base[:-1] + whole + b"\xbf")
        add("whole", base + whole + b"\xbf", base + b"\xbf" + whole)
    # A fault in ASCII beside one that is not, refused for the first from the left.
    add("order", b"g" + base[1:-1] + b"\xff", b"\xff" + base[1:-1] + b"g", b"{" + base + b"\xff")
    if fmt == "uuid":
        add("order", base[:8] + b"\xbf" + base[8:] + b"}", base[:13] + b"0" + base[14:] + b"\xbf")
        add("order", base.replace(b"-", b"") + b"\xff", base[:-1] + b"\n\xff", base + b"\n\xff")
        add("order", base + b"\xff" + base, base[:-1] + b"-\xbf", base[:-1] + b"\xbf-")
    else:
        add("order", base[:-1] + b"\n\xff", base + b"\n\xff", base + b"\xff" + base)
        add("order", base[:-1] + b"-\xbf", base[:-1] + b"\xbf-", b"{" + base[1:-1] + b"\xbf}")
    # The form is judged before an option, whether or not the option admits the UUID.
    for options in ({"versions": [1]}, {"versions": [7]}, {"variants": ["RESERVED_FUTURE"]}):
        add("options", base + b"\xbf", base[:-1] + b"\xbf", options=options)


def variants(w: Writer, fmt: str = "uuid") -> None:
    family = family_of(fmt, "variants")
    if fmt == "uuid":
        about = ("The variant of each first digit of the fourth group from 1 to f, as RFC"
                 " 9562 section 4.1's Table 1 gives it, and the version only where the variant is"
                 " the RFC's own.")  # fmt: skip
    else:
        about = (f"The variant of each first digit of uuid's fourth group from 1 to f, in the form"
                 f" of {fmt}, as RFC 9562 section 4.1's Table 1 gives it, and the version only where"
                 " the variant is the RFC's own.")  # fmt: skip
    cases = w.family(family, about)
    for digit in "123456789abcdef":
        for version in "0147f":
            text = f"01234567-89ab-{version}def-{digit}123-456789abcdef"
            w.read(cases, family, f"digit-{digit}", in_form(text, fmt), fmt=fmt)


def versions(w: Writer, fmt: str = "uuid") -> None:
    family = family_of(fmt, "versions")
    if fmt == "uuid":
        about = ("Each version RFC 9562 section 4.2 defines, 1 to 8, in each of the four"
                 " digits of the variant it defines.")  # fmt: skip
    else:
        about = (f"Each version RFC 9562 section 4.2 defines, 1 to 8, in the form of {fmt}, in each"
                 " of the four digits of the variant it defines.")  # fmt: skip
    cases = w.family(family, about)
    for version in "12345678":
        for digit in "89abAB":
            text = f"01234567-89ab-{version}def-{digit}123-456789abcdef"
            w.read(cases, family, f"v{version}", in_form(text, fmt), fmt=fmt)


def rfc_contradictions(w: Writer) -> None:
    cases = w.family(
        "choice-rfc-contradictions",
        "Where RFC 9562 contradicts itself and docs/answers.md"
        " rules: the variant of a first digit 0, and the order of version 1's time fields.",
    )
    for text in ["00000000-0000-0000-0000-000000000000", "00000000-0000-4000-0000-000000000000",
                 "01234567-89ab-4def-0123-456789abcdef", "ffffffff-ffff-1fff-0fff-ffffffffffff",
                 "00000000-0000-1000-0000-000000000000"]:  # fmt: skip
        w.read(cases, "choice-rfc-contradictions", "variant-of-zero", text)
    # Version 1: time_low is the lowest 32 bits, time_mid the next 16, time_high the highest 12, as
    # Appendix A.1's vector has them and section 5.1's prose does not.
    for text in ["00000001-0000-1000-8000-000000000000", "80000000-0000-1000-8000-000000000000",
                 "00000000-0001-1000-8000-000000000000", "00000000-8000-1000-8000-000000000000",
                 "00000000-0000-1001-8000-000000000000", "00000000-0000-1800-8000-000000000000",
                 "c232ab00-9414-11ec-b3c8-9f6bdeced846"]:  # fmt: skip
        w.read(cases, "choice-rfc-contradictions", "version-1-fields", text)


def choice_versions(w: Writer) -> None:
    cases = w.family(
        "choice-versions",
        "The version answered as it is in RFC 9562's variant, 0 and 9 to 15"
        " among them, and no version for any other variant, as docs/answers.md rules.",
    )
    for version in "09abcdefABCDEF":
        w.read(
            cases,
            "choice-versions",
            f"v{version.lower()}",
            f"01234567-89ab-{version}def-8123-456789abcdef",
        )
    for digit in "07cdef":
        for version in "1467":
            w.read(
                cases,
                "choice-versions",
                "other-variant",
                f"01234567-89ab-{version}def-{digit}123-456789abcdef",
            )


def times(w: Writer) -> None:
    cases = w.family(
        "times",
        "The time of versions 1, 6 and 7 at each end of its field and at each bit"
        " boundary, by the layouts of RFC 9562 sections 5.1, 5.6 and 5.7; no time for the"
        " other versions.",
    )
    for text in ["00000000-0000-1000-8000-000000000000", "00000000-0000-6000-8000-000000000000",
                 "00000000-0000-7000-8000-000000000000", "ffffffff-ffff-1fff-bfff-ffffffffffff",
                 "ffffffff-ffff-6fff-bfff-ffffffffffff", "ffffffff-ffff-7fff-bfff-ffffffffffff",
                 "0000270f-0000-1000-8000-000000000000", "00002710-0000-1000-8000-000000000000",
                 "13813fff-1dd2-11b2-8000-000000000000", "13814000-1dd2-11b2-8000-000000000000",
                 "13814001-1dd2-11b2-8000-000000000000", "1b21dd21-3813-6fff-8000-000000000000",
                 "1b21dd21-3814-6000-8000-000000000000", "1b21dd21-3814-6001-8000-000000000000",
                 "138118ef-1dd2-11b2-8000-000000000000", "00000000-0000-6001-8000-000000000000",
                 "00000000-0000-6800-8000-000000000000", "00000000-0001-6000-8000-000000000000",
                 "00000001-0000-6000-8000-000000000000", "80000000-0000-6000-8000-000000000000",
                 "00000000-0001-7000-8000-000000000000", "00000001-0000-7000-8000-000000000000",
                 "80000000-0000-7000-8000-000000000000", "00000000-0000-1000-bfff-ffffffffffff",
                 "00000000-0000-6000-bfff-ffffffffffff"]:  # fmt: skip
        w.read(cases, "times", "edge", text)
    for version in "234580":
        w.read(cases, "times", "none", f"01234567-89ab-{version}def-8123-456789abcdef")
    rng = random.Random(9562)
    for version in (1, 6, 7):
        for _ in range(20):
            value = uuid.UUID(int=rng.getrandbits(128))
            fields = value.int & ~(0xF << 76) & ~(0x3 << 62) | version << 76 | 0x2 << 62
            w.read(cases, "times", f"v{version}", str(uuid.UUID(int=fields)))


def choice_times(w: Writer) -> None:
    cases = w.family(
        "choice-times",
        "Times read as the library chooses where RFC 9562 leaves it open:"
        " version 7 to the millisecond whatever its rand_a holds, and the milliseconds of"
        " versions 1 and 6 rounded toward the past, before 1970 among them.",
    )
    for rand_a in ["000", "001", "800", "fff"]:
        w.read(cases, "choice-times", "v7-rand-a", f"017f22e2-79b0-7{rand_a}-98c4-dc0c0c07398f")
    for text in ["00000000-0000-1000-8000-000000000000", "00000001-0000-1000-8000-000000000000",
                 "00002711-0000-1000-8000-000000000000", "13813fff-1dd2-11b2-8000-000000000000",
                 "13814001-1dd2-11b2-8000-000000000000", "13811fff-1dd2-11b2-8000-000000000000",
                 "1b21dd21-3813-6fff-8000-000000000000", "1b21dd21-3814-6001-8000-000000000000"]:  # fmt: skip
        w.read(cases, "choice-times", "floor", text)


def options(w: Writer, fmt: str = "uuid") -> None:
    family = family_of(fmt, "options")
    if fmt == "uuid":
        about = ("The options variants and versions, alone and together, against a UUID of"
                 " each variant and of several versions, and the options that build no parser.")  # fmt: skip
    else:
        about = (f"The options variants and versions under {fmt}, alone and together, against a"
                 " UUID of each variant and of several versions, and after a syntax refusal.")  # fmt: skip
    cases = w.family(family, about)
    valid = in_form(VALID, fmt)
    texts = ["017f22e2-79b0-7cc3-98c4-dc0c0c07398f", "919108f7-52d1-4320-9bac-f847db4148a8",
             "c232ab00-9414-11ec-b3c8-9f6bdeced846", "00000000-0000-0000-0000-000000000000",
             "ffffffff-ffff-ffff-ffff-ffffffffffff", "01234567-89ab-4def-c123-456789abcdef",
             "01234567-89ab-0def-a123-456789abcdef", "01234567-89ab-fdef-b123-456789abcdef"]  # fmt: skip
    sets = [{"variants": ["IETF"]}, {"variants": ["NCS_COMPATIBLE"]},
            {"variants": ["MICROSOFT_COMPATIBLE", "RESERVED_FUTURE"]}, {"variants": list(VARIANT_NAMES)},
            {"versions": [7]}, {"versions": [4, 7]}, {"versions": [0]}, {"versions": [15]},
            {"versions": list(range(16))}, {"variants": ["IETF"], "versions": [4]},
            {"variants": ["IETF", "NCS_COMPATIBLE"], "versions": [1]},
            {"variants": ["NCS_COMPATIBLE", "IETF"], "versions": [7]}]  # fmt: skip
    for opts in sets:
        for text in texts:
            w.read(cases, family, "admits", in_form(text, fmt), options=opts, fmt=fmt)
    # A text not of the form is refused for that first, whatever the options.
    for opts in [{"versions": [7]}, {"variants": ["IETF"]}]:
        for text in ["1-2-3-4-5", valid + "0", "g" + valid[1:]]:
            w.read(cases, family, "syntax-first", text, options=opts, fmt=fmt)
    # Options that build no parser build none whatever the form, and are stated of uuid alone.
    if fmt != "uuid":
        return
    for opts in [{"versions": [16]}, {"versions": [-1]}, {"versions": [4, 16]}, {"versions": [9007199254740991]},
                 {"versions": [-9007199254740991]}, {"variants": ["NCS_COMPATIBLE"], "versions": [4]},
                 {"variants": ["MICROSOFT_COMPATIBLE", "RESERVED_FUTURE"], "versions": [0]},
                 {"variants": ["NCS_COMPATIBLE"], "versions": [16]},
                 # A list that admits is the set it holds: empty, it admits nothing.
                 {"variants": []}, {"versions": []}, {"variants": [], "versions": [4]},
                 {"variants": ["IETF"], "versions": []}]:  # fmt: skip
        assert not builds(opts)
        cases.append(
            {
                "id": w.next_id(family, "refused"),
                "format": fmt,
                "options": opts,
                "refused": {"options": True},
            }
        )


def writes(w: Writer, fmt: str = "uuid") -> None:
    family = family_of(fmt, "writes")
    if fmt == "uuid":
        about = ("UUIDs given as their 16 octets written as RFC 9562's form in lower case, the high"
                 " bit of the first and the ninth octet each set and clear, the text written by"
                 " Python's uuid.")  # fmt: skip
    else:
        about = (f"UUIDs given as their 16 octets written in the form of {fmt} in lower case, the"
                 " high bit of the first and the ninth octet each set and clear, the text written by"
                 " Python's uuid.")  # fmt: skip
    cases = w.family(family, about)
    halves = [0, 1, 2**63 - 1, 2**63, 2**64 - 1, 0x0123456789ABCDEF, 0xFEDCBA9876543210, 0x8000000000000001]  # fmt: skip
    for most in halves:
        for least in halves[::2]:
            w.write(cases, family, "halves", most, least, fmt=fmt)


def writing_options(w: Writer, fmt: str = "uuid") -> None:
    family = family_of(fmt, "writing-options")
    under = "" if fmt == "uuid" else f" by {fmt}"
    cases = w.family(
        family,
        f"UUIDs written{under} under the options variants and versions, judged as the read of the"
        " text each would write: each variant at the first digits that bound it and past them, sets"
        " with a gap among them, each version listed and its neighbours, a member named twice, a"
        " version of another variant, the two options together with variants judged first, and"
        " texts in upper case read under options and written in lower case.",
    )

    def write(group: str, most: int, least: int, options: dict) -> None:
        w.write(cases, family, group, most, least, options, fmt=fmt)

    def halves(version: str, digit: str) -> tuple[int, int]:
        """The UUID whose version digit and first digit of the fourth group are these, the rest of
        its digits fixed and none zero, so that a write that drops or moves a digit is found."""
        value = int(f"01234567-89ab-{version}def-{digit}123-456789abcdef".replace("-", ""), 16)
        return value >> 64, value & (2**64 - 1)

    # A variant is the first digit of the fourth group: 0 to 7, 8 to b, c and d, e and f (RFC 9562
    # section 4.1, Table 1). Each set is asked at the first and last digit of every variant, so
    # that each digit that bounds a variant is met from both sides.
    # Two sets have a gap, a variant between two listed that is refused, one of them listed out of
    # Table 1's order, so that a set kept as the range from its least member to its greatest is
    # found; and one names a variant twice, which admits what it would named once (The options).
    edges = "078bcdef"
    for variants in [["NCS_COMPATIBLE"], ["IETF"], ["MICROSOFT_COMPATIBLE"], ["RESERVED_FUTURE"],
                     ["MICROSOFT_COMPATIBLE", "RESERVED_FUTURE"], list(VARIANT_NAMES),
                     ["NCS_COMPATIBLE", "MICROSOFT_COMPATIBLE"], ["RESERVED_FUTURE", "IETF"],
                     ["IETF", "IETF"]]:  # fmt: skip
        for digit in edges:
            write("variants", *halves("4", digit), {"variants": variants})

    # A version listed, its neighbours, and 0 and 15, the ends of the field, in the IETF variant.
    # The set of all sixteen is asked at every version, 0, 7 and 15 first; a set that names a
    # version twice admits what it would named once.
    def versions_at(versions: list[int], near: list[int]) -> None:
        for i, version in enumerate(near):
            digit = "8b"[i % 2]
            write("versions", *halves(f"{version:x}", digit),
                    {"versions": versions})  # fmt: skip

    def neighbours(versions: list[int]) -> list[int]:
        return sorted({n for v in versions for n in (v - 1, v, v + 1) if 0 <= n <= 15} | {0, 15})

    for versions in [[7], [4, 7], [0], [15]]:
        versions_at(versions, neighbours(versions))
    every = list(range(16))
    versions_at(every, [0, 7, 15])
    versions_at(every, [n for n in every if n not in (0, 7, 15)])
    versions_at([7, 7], neighbours([7]))
    # versions admits the IETF variant alone: a UUID of another variant is refused for it whatever
    # its version digit holds, a listed one among them, and the Nil and the Max UUIDs with it.
    for versions in [[4], list(range(16))]:
        for digit in "07cdef":
            write("other-variant", *halves("4", digit),
                    {"versions": versions})  # fmt: skip
    for versions in [[0], [15], list(range(16))]:
        write("other-variant", 0, 0, {"versions": versions})
        write("other-variant", 2**64 - 1, 2**64 - 1, {"versions": versions})
    # Both options: variants is judged first, so a UUID both refuse is refused for variants; one
    # of a variant listed and no version, refused for versions.
    for options, values in [
        ({"variants": ["IETF"], "versions": [4]},
         [("4", "8"), ("7", "b"), ("4", "0"), ("7", "c")]),
        ({"variants": ["IETF", "NCS_COMPATIBLE"], "versions": [1]},
         [("1", "0"), ("1", "7"), ("1", "8"), ("2", "b"), ("1", "c"), ("1", "e")]),
    ]:  # fmt: skip
        for version, digit in values:
            write("together", *halves(version, digit), options)
    for options in [{"variants": ["NCS_COMPATIBLE", "IETF"], "versions": [7]},
                    {"variants": ["RESERVED_FUTURE", "IETF"], "versions": [15]}]:  # fmt: skip
        write("together", 0, 0, options)
        write("together", 2**64 - 1, 2**64 - 1, options)
    # The Nil UUID is of the variant NCS_COMPATIBLE, and the Max of RESERVED_FUTURE.
    for variant in VARIANT_NAMES:
        write("nil-max", 0, 0, {"variants": [variant]})
        write("nil-max", 2**64 - 1, 2**64 - 1, {"variants": [variant]})
    # A text in upper case, or mixed, read under options: the write of its value is in lower case
    # whatever the options, and a value they refuse is written again refused for the same option.
    for text, options in [
        ("017F22E2-79B0-7CC3-98C4-DC0C0C07398F", {"versions": [7]}),
        ("017F22E2-79B0-7CC3-98C4-DC0C0C07398F", {"variants": ["IETF"]}),
        ("017F22E2-79B0-7CC3-98C4-DC0C0C07398F", {"variants": ["IETF"], "versions": [7]}),
        ("C232AB00-9414-11EC-B3C8-9F6BDECED846", {"versions": [1, 6]}),
        ("F81d4FAE-7dEc-11D0-a765-00A0c91E6bF6", {"variants": list(VARIANT_NAMES)}),
        ("FFFFFFFF-FFFF-FFFF-FFFF-FFFFFFFFFFFF", {"variants": ["RESERVED_FUTURE"]}),
        ("017F22E2-79B0-7CC3-98C4-DC0C0C07398F", {"versions": [4]}),
        ("017F22E2-79B0-7CC3-98C4-DC0C0C07398F", {"variants": ["NCS_COMPATIBLE"]}),
        ("FFFFFFFF-FFFF-FFFF-FFFF-FFFFFFFFFFFF", {"versions": [15]}),
    ]:
        w.read(cases, family, "upper-case", in_form(text, fmt), options=options, fmt=fmt)


def module_tables(w: Writer) -> None:
    cases = w.family(
        "module-tables",
        "The refusals and reads first stated as one port's test tables, of which no port is the"
        " reference, each answered here by the form and Python's uuid.",
    )
    for text in ["", "f81d4fae", "f81d4fae-7dec-11d0-a765-00a0c91e6bf", VALID + "0", VALID + "-", VALID + " ",
                 VALID + "\n", "f81d4fae-", "f81d4fae7dec-11d0-a765-00a0c91e6bf6", "f81d4fae-7dec11d0-a765-00a0c91e6bf6",
                 "f81d4fae-7dec-11d0a765-00a0c91e6bf6", "f81d4fae-7dec-11d0-a76500a0c91e6bf6",
                 "f81d4fae\u20107dec-11d0-a765-00a0c91e6bf6", "g81d4fae-7dec-11d0-a765-00a0c91e6bf6",
                 "f81d4fae-7dec-11d0-a765-00a0c91e6bfG", "f81d4fae-7dec-11d0-a765-00a0c91e6bf+",
                 "\uff11" + VALID[1:], "\x00" + VALID[1:], "01234567-89ab-cdef-0123-456789abcdef",
                 "00000000-0000-4000-8000-000000000000", "00000000-0000-4000-9000-000000000000",
                 "00000000-0000-4000-A000-000000000000", "00000000-0000-4000-B000-000000000000",
                 "00000000-0000-7fff-bfff-ffffffffffff"]:  # fmt: skip
        w.read(cases, "module-tables", "text", text)


def sampled(w: Writer, fmt: str = "uuid") -> None:
    family = family_of(fmt, "sampled")
    under = "" if fmt == "uuid" else f" in the form of {fmt}"
    cases = w.family(
        family,
        f"UUIDs of random bits written{under} in random case, and each with one character"
        " replaced, removed or added at random, seeded so that every run draws the same.",
    )
    # uuid's 200 draws, and 100 of each other form, each from a seed of its own.
    rng = random.Random({"uuid": 4122, "uuid-compact": 32, "uuid-braced": 38}[fmt])
    alphabet = "0123456789abcdefABCDEF-gG {}xé"
    for _ in range(200 if fmt == "uuid" else 100):
        value = rng.getrandbits(128)
        text = text_of(value >> 64, value & (2**64 - 1), fmt)
        text = "".join(c.upper() if rng.random() < 0.3 else c for c in text)
        w.read(cases, family, "valid", text, fmt=fmt)
        at = rng.randrange(len(text))
        kind = rng.randrange(3)
        c = rng.choice(alphabet)
        changed = (text[:at] + c + text[at + 1 :] if kind == 0 else text[:at] + text[at + 1 :] if kind == 1
                   else text[:at] + c + text[at:])  # fmt: skip
        w.read(cases, family, "changed", changed, fmt=fmt)


if __name__ == "__main__":
    lc.main_write(HERE, families)
