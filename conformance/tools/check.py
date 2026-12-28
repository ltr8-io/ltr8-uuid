"""Checks the suite without any port: every file and case against the contract in
``../cases/README.md`` and the format below, the README's table of families against the files, and
that the suite and the disputed cases are as ``write_cases.py`` writes them. The format is given a
``write``, the checker's own means of a write, to which the shared code holds every ``value`` case
both ways. Two checks of the write that the shared code does not make are this hub's, by the same
means: that every accepted case's ``written`` is the write of the value read under the case's
options, and that the value of every text refused for an option is written again refused for that
option. Exits 1 on any fault, naming each: the hub's first, then the shared check's.

usage: check.py [--cases DIR]

Given ``--cases``, it checks that directory and not the hub's, and skips the comparison with the
writer: it is how a copy with planted faults is checked.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import ltr8cases as lc  # noqa: E402
import write_cases  # noqa: E402

OCTETS = "[0-9a-f]{32}"
VARIANT = "NCS_COMPATIBLE|IETF|MICROSOFT_COMPATIBLE|RESERVED_FUTURE"
READ = lc.an_object(
    {
        "octets": lc.a_string(OCTETS),
        "variant": lc.a_string(VARIANT),
        "version": lc.an_int(0, 15),
        "timestamp": lc.a_string("0|[1-9][0-9]*"),
        "unix_millis": lc.an_int(-lc.LARGEST),
        "instant": lc.a_string("0|-?[1-9][0-9]*"),
    },
    optional=frozenset({"version", "timestamp", "unix_millis", "instant"}),
)
# A UUID to write is its 16 octets alone (The value).
WRITE = lc.an_object({"octets": lc.a_string(OCTETS)})


def value(v) -> str | None:
    """A value read, or a value to be written: whichever its keys say it is."""
    return WRITE(v) if isinstance(v, dict) and set(v) == {"octets"} else READ(v)


def versions(v):
    if not isinstance(v, list):
        return "no array of integers"
    for n in v:
        fault = lc.an_int(-lc.LARGEST)(n)
        if fault:
            return fault
    return None


# The checker's own means of a write, written from the README and sharing nothing with
# write_cases.py: the variant from the high bits of the ninth octet, the version from the high
# nibble of the seventh, and the text from the octets in their groups.

# The variant of each value of the ninth octet's three high bits (RFC 9562 section 4.1, Table 1).
VARIANT_OF_BITS = (
    ["NCS_COMPATIBLE"] * 4 + ["IETF"] * 2 + ["MICROSOFT_COMPATIBLE", "RESERVED_FUTURE"]
)
GROUPS = (4, 2, 2, 2, 6)
NO_PARSER = ("constraint", "options", None)
NO_VALUE = ("reason", "NO_VALUE")


def spelled(octets: bytes) -> str:
    """RFC 9562 section 4's form of the octets, in lower case: each group's octets as two digits."""
    out, at = [], 0
    for size in GROUPS:
        out.append("".join(f"{b:02x}" for b in octets[at : at + size]))
        at += size
    return "-".join(out)


def admits(options: dict) -> bool:
    """Whether a parser is made with the options (The options): neither list empty, every version
    from 0 to 15, and no versions beside variants that lack IETF."""
    variants, versions_ = options.get("variants"), options.get("versions")
    if variants == [] or versions_ == []:
        return False
    if versions_ is not None and any(not (type(n) is int and 0 <= n < 16) for n in versions_):
        return False
    return not (versions_ and variants and "IETF" not in variants)


def hub_write(v, options: dict) -> tuple:
    """What the format made with ``options`` writes for ``v``: ``("written", text)``, or
    ``("constraint", name, None)`` for the option it breaks, ``variants`` judged before
    ``versions``. It returns for every value and never raises: a value of no UUID's shape answers
    ``NO_VALUE``, and options of no parser ``NO_PARSER``, which no case states."""
    try:
        octets = bytes.fromhex(v["octets"])
        if len(octets) != 16 or set(v) != {"octets"}:
            return NO_VALUE
        if not admits(options):
            return NO_PARSER
        variant = VARIANT_OF_BITS[octets[8] >> 5]
        version = octets[6] >> 4 if variant == "IETF" else None
        if "variants" in options and variant not in options["variants"]:
            return ("constraint", "variants", None)
        if "versions" in options and version not in options["versions"]:
            return ("constraint", "versions", None)
        return ("written", spelled(octets))
    except (AttributeError, KeyError, TypeError, ValueError):
        return NO_VALUE


# The text of the form, by a regular expression of RFC 9562 section 4: the octets a text names.
TEXT = re.compile(
    r"([0-9a-fA-F]{8})-([0-9a-fA-F]{4})-([0-9a-fA-F]{4})-([0-9a-fA-F]{4})-([0-9a-fA-F]{12})"
)


def write_faults(cases_dir: Path) -> list[str]:
    """What the shared checker cannot see of a write, held to ``hub_write``: an accepted case's
    ``written`` is the write of the value read under the case's options, and the value of a text
    refused for an option, written again under all the case's options, is refused for that one.
    A file that is no family's JSON is the shared checker's to report, and is passed over."""
    faults: list[str] = []
    for path in lc.family_files(cases_dir):
        try:
            cases = json.loads(path.read_text(encoding="ascii"))["cases"]
        except (ValueError, KeyError, TypeError, UnicodeDecodeError):
            continue
        for case in cases if isinstance(cases, list) else []:
            if not isinstance(case, dict) or "input" not in case:
                continue
            where = f"{path.stem}: case {case.get('id', '?')}"
            options = case.get("options", {})
            options = options if isinstance(options, dict) else {}
            if "written" in case and isinstance(case.get("accepted"), dict):
                got = hub_write({"octets": case["accepted"].get("octets")}, options)
                if got != ("written", case["written"]):
                    faults.append(f"{where}: written {case['written']!r}, where the hub's write"
                                  f" of the value read answers {got}")  # fmt: skip
            refused = case.get("refused")
            if isinstance(refused, dict) and "constraint" in refused:
                found = TEXT.fullmatch(case["input"]) if isinstance(case["input"], str) else None
                if found is None:
                    faults.append(
                        f"{where}: refused for {refused['constraint']}, and no UUID's text"
                    )
                    continue
                got = hub_write({"octets": "".join(found.groups()).lower()}, options)
                if got != ("constraint", refused["constraint"], None):
                    faults.append(f"{where}: refused for {refused['constraint']}, where the hub's"
                                  f" write of its value again answers {got}")  # fmt: skip
    return faults


SPEC = lc.Spec(
    {
        "uuid": lc.Format(
            "uuid",
            writes=True,
            octets=True,
            written=True,
            options={"variants": lc.strings(VARIANT), "versions": versions},
            reasons={"LENGTH": True, "SEPARATOR": True, "DIGIT": True},
            constraints=frozenset({"variants", "versions"}),
            value=value,
            options_refused=True,
            write=hub_write,
        )
    }
)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    cases = args.cases or HERE.parent / "cases"
    faults = write_faults(cases)
    for fault in faults:
        print(fault)
    # The shared check runs whatever the hub's found, so that each fault of either is named.
    # Given the hub's faults, its last line counts them with its own.
    try:
        lc.main_check(SPEC, cases, None if args.cases else write_cases.families, faults)
    except SystemExit as e:
        status = e.code
    else:
        status = 0
    sys.exit(1 if faults or status else 0)


if __name__ == "__main__":
    main()
