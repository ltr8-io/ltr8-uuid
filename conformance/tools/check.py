"""Checks the suite without any port: every file and case against the contract in
``../cases/README.md`` and the format below, the README's table of families against the files, and
that the suite and the disputed cases are as ``write_cases.py`` writes them. Exits 1 on any fault,
naming each.

usage: check.py [--cases DIR]

Given ``--cases``, it checks that directory and not the hub's, and skips the comparison with the
writer: it is how a copy with planted faults is checked.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import ltr8cases as lc  # noqa: E402
import write_cases  # noqa: E402

HALF = "[0-9a-f]{16}"
VARIANT = "NCS_COMPATIBLE|IETF|MICROSOFT_COMPATIBLE|RESERVED_FUTURE"
VALUE = lc.an_object(
    {
        "most": lc.a_string(HALF),
        "least": lc.a_string(HALF),
        "variant": lc.a_string(VARIANT),
        "version": lc.an_int(0, 15),
        "timestamp": lc.a_string("0|[1-9][0-9]*"),
        "unix_millis": lc.an_int(-lc.LARGEST),
        "instant": lc.an_object(
            {"seconds": lc.an_int(-lc.LARGEST), "nanos": lc.an_int(0, 999_999_999)}
        ),
    },
    optional=frozenset({"variant", "version", "timestamp", "unix_millis", "instant"}),
)


def versions(v):
    if not isinstance(v, list) or not v:
        return "no array of integers"
    for n in v:
        fault = lc.an_int(-lc.LARGEST)(n)
        if fault:
            return fault
    return None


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
            value=VALUE,
            options_refused=True,
        )
    }
)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    cases = args.cases or HERE.parent / "cases"
    lc.main_check(SPEC, cases, None if args.cases else write_cases.families)


if __name__ == "__main__":
    main()
