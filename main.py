"""Entry program for u-jackxyz72-taste-of-home-one-line-one-trick-510c45f4.

Writes the one home-recipe line (dish plus the single trick that
makes it taste like home) to entry.txt under MAKEFUN_OUTPUT_DIR
(default /output). Deterministic, standard library only, no network.
"""
import hashlib
import os
import sys

# Dish: grandma's tomato eggs. The trick is patience, not spice,
# and it is the only trick in the line --
# tomatoes cooked until they slump and sweeten, a pinch of sugar,
# eggs folded in barely set. The last clause lands the home feeling.
# Revised once: "Sunday at her table" replaced a plainer ending so
# the line finishes on a place and a day, not an adjective.
LINE = (
    "Grandma's tomato eggs: fry the tomatoes until they slump and "
    "sweeten, add a pinch of sugar, then fold in barely-set eggs so "
    "it tastes like Sunday at her table."
)
LIMIT = 200


def entry_line() -> str:
    line = LINE.strip()
    assert 1 <= len(line) <= LIMIT, f"entry is {len(line)} chars, limit {LIMIT}"
    assert "\n" not in line, "entry must be one line"
    return line


def digest(line: str) -> str:
    return hashlib.sha256(line.encode("utf-8")).hexdigest()[:16]


def audit(line: str) -> dict:
    """Small deterministic audit of the entry's shape."""
    words = line.split()
    return {
        "chars": len(line),
        "words": len(words),
        "longest_word": max(len(w.strip(".,;")) for w in words),
        "has_digit": any(ch.isdigit() for ch in line),
        "digest": digest(line),
    }


def main(argv: list[str]) -> int:
    line = entry_line()
    if "--selftest" in argv:
        again = entry_line()
        assert again == line and digest(again) == digest(line)
        report = audit(line)
        assert report["chars"] == len(line)
        print(f"selftest ok: {len(line)}/{LIMIT} chars, digest {digest(line)}")
        return 0
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(line + "\n")
    print(f"wrote {path}: {len(line)}/{LIMIT} chars, digest {digest(line)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
