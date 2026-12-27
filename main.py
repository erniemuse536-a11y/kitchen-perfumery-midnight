"""Kitchen Perfumery (make.fun entry).

Writes the recipe to /output/entry.txt (the file the sealed scorer
reads, at most 1000 UTF-8 characters) and echoes it to stdout.
"""

import os
import re
from pathlib import Path

ENTRY = (
    "Midnight Counter (30 g): perfumer's alcohol 24.0 g; cosmetic-grade "
    "vanilla extract 2.2 g; strong black-coffee tincture 1.4 g; jasmine "
    "absolute diluted 10% 0.7 g; orange-blossom absolute diluted 10% 0.5 g; "
    "pear accord 0.4 g; pink-pepper essential oil 0.15 g; patchouli "
    "essential oil 0.35 g; cedarwood essential oil 0.3 g. The bitter coffee "
    "cuts the vanilla so it reads deep and gourmand, never like a cafe "
    "latte. Mix: dissolve vanilla, coffee and absolutes in the alcohol, add "
    "pear and florals, then pink pepper, patchouli and cedar last; swirl "
    "gently, no foamy shaking. Seal in dark glass, macerate 14 days cool "
    "and dark, swirl daily the first week, rest 3 days, decant or filter "
    "if cloudy. Safety: patch-test inner elbow for 24 hours, stop if red "
    "or itchy; avoid eyes, broken skin and children; flammable, keep from "
    "flame and heat. Inspired by public notes, not a proprietary formula."
)


REQUIRED = (
    "coffee", "vanilla", "jasmine", "orange-blossom", "pear",
    "pink-pepper", "patchouli", "cedarwood", "mix:", "macerate",
    "patch-test", "flammable",
)

# Each of the nine ingredients must carry its own gram amount, and the
# amounts must add up to the stated 30 g batch.
GRAM_AMOUNT = re.compile(r"(\d+(?:\.\d+)?) g(?=[;.])")


def validate(entry: str) -> str:
    """Enforce the gate locally: <=1000 UTF-8 chars, all brief elements."""
    if "\n" in entry or "\r" in entry:
        raise ValueError("entry must be a single block without newlines")
    if entry != entry.strip():
        raise ValueError("entry must not have leading/trailing whitespace")
    if not 1 <= len(entry) <= 1000:
        raise ValueError(f"entry is {len(entry)} characters, gate is <=1000")
    utf8_len = len(entry.encode("utf-8"))
    if utf8_len > 1000:
        raise ValueError(f"entry is {utf8_len} UTF-8 bytes, gate is <=1000")
    lowered = entry.lower()
    missing = [word for word in REQUIRED if word not in lowered]
    if missing:
        raise ValueError(f"entry missing required elements: {missing}")
    if "patch-test" in lowered and "24 hours" not in lowered:
        raise ValueError("patch-test step must state its duration")
    if not re.search(r"macerate \d+ days", lowered):
        raise ValueError("maceration step must state its duration in days")
    amounts = [float(value) for value in GRAM_AMOUNT.findall(entry)]
    if len(amounts) < 9:
        raise ValueError("every ingredient needs a gram amount")
    if abs(sum(amounts) - 30.0) > 0.05:
        raise ValueError(
            f"ingredient grams sum to {sum(amounts):.2f} g, batch is 30 g"
        )
    return entry


def main() -> None:
    entry = validate(ENTRY)
    os.umask(0o022)
    out_dir = Path("/output")
    try:
        out_dir.mkdir(parents=True, exist_ok=True)
        target = out_dir / "entry.txt"
        target.write_text(entry + "\n", encoding="utf-8")
        target.chmod(0o644)
    except OSError:
        # Local run outside the grader: still show the entry.
        pass
    print(entry)


if __name__ == "__main__":
    main()
