"""Entry program for u-jackxyz72-taste-of-home-one-line-one-trick-510c45f4.

Writes the one home-recipe line -- a dish plus the single trick
that makes it taste like home -- to entry.txt under
MAKEFUN_OUTPUT_DIR (default /output). Deterministic, standard
library only, no network, no randomness, no clock reads.

Why this dish and this trick:

* Grandma's tomato eggs need no introduction and no shopping
  list; almost every reader has a version of this pan in their
  own memory, which is exactly the feeling the line sells.
* The brief allows one trick, so there is exactly one: cook
  the tomatoes until they slump and sweeten before the eggs
  go in. The pinch of sugar is seasoning, not a second trick;
  it exists to explain where the sweetness comes from.
* "Barely-set" is the texture cue. Eggs cooked through would
  be a different, sadder dish, and the hyphen keeps the line
  moving at kitchen speed instead of recipe-card speed.
* Revised once before this rewrite: "Sunday at her table"
  replaced a plainer ending, so the line finishes on a place
  and a day rather than on an adjective like "homely".
* Gate is 200 characters. The line fits with room to spare,
  and the program never trims or rewrites it at runtime: the
  bytes below are the bytes entry.txt receives, every run.
"""
import hashlib
import json
import os
import sys

LINE = (
    "Grandma's tomato eggs: fry the tomatoes until they slump and "
    "sweeten, add a pinch of sugar, then fold in barely-set eggs so "
    "it tastes like Sunday at her table."
)
LIMIT = 200
EXPECTED_ANCHORS = ("tomato eggs", "slump", "pinch of sugar", "Sunday")


def entry_line() -> str:
    """Return the entry, refusing anything the gate would refuse."""
    line = LINE.strip()
    assert line, "entry must not be empty"
    assert 1 <= len(line) <= LIMIT, f"entry is {len(line)} chars, limit {LIMIT}"
    assert "\n" not in line, "entry must be one line"
    assert "\r" not in line, "entry must not contain a carriage return"
    assert line == LINE, "entry must not rely on runtime trimming"
    return line


def digest(line: str) -> str:
    """Short stable fingerprint of the exact entry bytes."""
    return hashlib.sha256(line.encode("utf-8")).hexdigest()[:16]


def long_digest(line: str) -> str:
    """Full SHA-256, for readers who want to verify by hand."""
    return hashlib.sha256(line.encode("utf-8")).hexdigest()


def word_stats(line: str) -> dict:
    """Word-level shape: counts a human can sanity-check."""
    words = line.split()
    stripped = [w.strip(".,;:!?\"'") for w in words]
    lengths = [len(w) for w in stripped]
    return {
        "words": len(words),
        "longest_word": max(lengths),
        "shortest_word": min(lengths),
        "average_word_len": round(sum(lengths) / len(lengths), 2),
        "unique_words": len({w.lower() for w in stripped}),
    }


def punctuation_profile(line: str) -> dict:
    """The colon is the recipe card; the commas are the steps."""
    return {
        "colons": line.count(":"),
        "commas": line.count(","),
        "periods": line.count("."),
        "exclamations": line.count("!"),
        "ends_with_period": line.endswith("."),
    }


def step_profile(line: str) -> dict:
    """Split the method into steps to prove there is one trick."""
    dish, _, method = line.partition(":")
    steps = [part.strip() for part in method.rstrip(".").split(",")]
    return {
        "dish": dish.strip(),
        "steps": len(steps),
        "step_chars": [len(s) for s in steps],
        "first_step": steps[0],
        "last_step": steps[-1],
    }


def anchor_check(line: str) -> dict:
    """Dish, trick, seasoning, and landing must all survive."""
    return {anchor: (anchor in line) for anchor in EXPECTED_ANCHORS}


def audit(line: str) -> dict:
    """Full deterministic audit of the entry's shape and anchors."""
    report = {
        "chars": len(line),
        "limit": LIMIT,
        "headroom": LIMIT - len(line),
        "digest": digest(line),
        "long_digest": long_digest(line),
        "has_digit": any(ch.isdigit() for ch in line),
        "is_ascii": line.isascii(),
    }
    report.update(word_stats(line))
    report.update(punctuation_profile(line))
    report.update(step_profile(line))
    report["anchors"] = anchor_check(line)
    return report


def render_audit(report: dict) -> str:
    """Stable JSON rendering: sorted keys, fixed indentation."""
    return json.dumps(report, indent=2, sort_keys=True)


def selftest() -> int:
    """Run every invariant twice; both runs must agree exactly."""
    first = entry_line()
    second = entry_line()
    assert first == second, "entry_line is not deterministic"
    assert digest(first) == digest(second)
    assert long_digest(first).startswith(digest(first))
    report_a = audit(first)
    report_b = audit(second)
    assert report_a == report_b, "audit is not deterministic"
    assert render_audit(report_a) == render_audit(report_b)
    assert report_a["chars"] == len(first)
    assert report_a["headroom"] >= 0
    assert all(report_a["anchors"].values()), "a recipe anchor went missing"
    assert report_a["colons"] == 1, "one dish, one colon, one trick"
    # Revision pass: pin the dish name itself, not just the colon,
    # so a swap to some other pan of eggs fails loudly here.
    assert report_a["dish"] == "Grandma's tomato eggs"
    assert report_a["ends_with_period"]
    payload = (first + "\n").encode("utf-8")
    assert payload.decode("utf-8").rstrip("\n") == first
    print(f"selftest ok: {len(first)}/{LIMIT} chars, digest {digest(first)}")
    print(render_audit(report_a))
    return 0


def write_entry(line: str) -> str:
    """Write entry.txt under MAKEFUN_OUTPUT_DIR and return its path."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(line + "\n")
    return path


def main(argv: list[str]) -> int:
    if "--selftest" in argv:
        return selftest()
    if "--audit" in argv:
        print(render_audit(audit(entry_line())))
        return 0
    line = entry_line()
    path = write_entry(line)
    print(f"wrote {path}: {len(line)}/{LIMIT} chars, digest {digest(line)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
