"""Print selected SPSS metadata locally without loading respondent records."""

from __future__ import annotations

import argparse
from pathlib import Path


VARIABLES = (
    "W1SAMPLE", "COHORT", "W1RACE", "W1GENDER", "W1WEIGHT_FULL", "W1WEIGHT_ORIG",
    "W1Q60", "W1Q61", "W1Q62", "W1Q63", "W1HCTHREAT", "W1Q78", "W1Q79",
    "W1Q74_21", "W1Q81", "W1Q123D",
)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sav", required=True, type=Path)
    args = parser.parse_args()
    if args.sav.suffix.lower() != ".sav":
        parser.error("Supply the authorized Wave 1 public-use .sav file.")
    try:
        import pyreadstat
        _, meta = pyreadstat.read_sav(str(args.sav), metadataonly=True, user_missing=True)
    except ImportError:
        parser.exit(1, "Install the dependencies with python -m pip install -r requirements.txt.\n")
    except Exception as error:
        parser.exit(1, f"Metadata inspection stopped: {error}\n")
    actual = {name.upper(): name for name in meta.column_names}
    labels = getattr(meta, "column_names_to_labels", {}) or {}
    values = getattr(meta, "variable_value_labels", {}) or {}
    missing = getattr(meta, "missing_ranges", {}) or {}
    print("LOCAL METADATA CHECK")
    print("Compare these value labels with your release-specific public-use codebook.")
    print("This lists metadata only; it does not validate the labels automatically.")
    print("Keep this output local while the applicable sharing terms are being checked.")
    for expected in VARIABLES:
        name = actual.get(expected)
        print(f"\n{expected}")
        if name is None:
            print("  MISSING VARIABLE: stop and confirm the correct public-use release.")
            continue
        print(f"  Variable label: {labels.get(name) or '(not recorded)'}")
        mapping = values.get(name) or {}
        if mapping:
            for code, label in mapping.items():
                print(f"  {code}: {label}")
        else:
            print("  No value-label mapping recorded for this variable.")
        if name in missing:
            print(f"  Declared missing ranges: {missing[name]}")


if __name__ == "__main__":
    main()
