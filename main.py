#!/usr/bin/env python3
"""One bold line: a crypto and AI prediction for 2027.

The entry is a single fixed sentence. Running this program writes that
sentence, and nothing else, to ``entry.txt`` inside the directory named
by ``MAKEFUN_OUTPUT_DIR`` (``./output`` when the variable is unset), then
proves the file on disk is exactly the sentence by reading it back and
validating it against the competition gate.

Standard library only. No input is read, no clock or randomness is used,
and no network call is made, so every run writes the same bytes.
"""

import argparse
import hashlib
import os
import sys
import unicodedata

LINE = (
    "When 2027 closes, the top liquidity provider on a leading Solana "
    "exchange will be software whose owner has never watched it trade, "
    "quoting both sides of the book every second of every day."
)

MAX_CHARS = 200
TERMINATORS = ".!?"


def validate(text):
    """Check one candidate line against the competition gate.

    Returns None when the line passes; raises ValueError naming the
    first rule it breaks otherwise.
    """
    if not isinstance(text, str):
        raise ValueError("entry is not text")
    if len(text) < 1 or len(text) > MAX_CHARS:
        raise ValueError(
            "entry is %d characters, gate allows 1 to %d"
            % (len(text), MAX_CHARS)
        )
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be a single line")
    if text != text.strip():
        raise ValueError("entry has leading or trailing whitespace")
    if not text.strip():
        raise ValueError("entry is only whitespace")
    for char in text:
        if unicodedata.category(char).startswith("C"):
            raise ValueError("entry holds a control character")
    if "  " in text:
        raise ValueError("entry holds a double space")
    if "2027" not in text:
        raise ValueError("entry does not name the year 2027")
    if text[-1] not in TERMINATORS:
        raise ValueError("entry does not end with terminal punctuation")
    if not any(char.isalpha() for char in text):
        raise ValueError("entry holds no letter")
    return None


def write_entry():
    """Validate the line, write it, and prove the bytes on disk."""
    validate(LINE)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "output"
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.txt")
    encoded = LINE.encode("utf-8")
    with open(target, "wb") as handle:
        handle.write(encoded)
    # The grader reads /output as a different user, so the file must be
    # readable by anyone, whatever umask this run inherited.
    os.chmod(target, 0o644)
    with open(target, "rb") as handle:
        on_disk = handle.read()
    if on_disk != encoded:
        raise SystemExit("read-back mismatch: entry.txt is not the line")
    validate(on_disk.decode("utf-8"))
    digest = hashlib.sha256(on_disk).hexdigest()
    print("wrote %s (%d chars, %d bytes, sha256 %s)"
          % (target, len(LINE), len(encoded), digest))
    print(LINE)
    return 0


def self_test():
    """Run the gate checks over passing and failing cases."""
    cases = [
        ("the line itself", LINE, True),
        ("one-char minimum", "x", False),          # no terminal punctuation
        ("short line naming 2027", "In 2027.", True),
        ("200-char boundary", "a" * 195 + "2027" + ".", True),
        ("201 chars", "a" * 200 + ".", False),
        ("empty", "", False),
        ("whitespace only", "   ", False),
        ("leading space", " " + LINE, False),
        ("trailing space", LINE + " ", False),
        ("two lines", "First line.\nSecond line.", False),
        ("control character", "Bad\x01line.", False),
        ("double space", "Two  spaces here.", False),
        ("no terminal punctuation", "No full stop at the end", False),
        ("no year 2027", "A prediction with no year in it.", False),
        ("no letters", "12345.", False),
        ("line plus newline", LINE + "\n", False),
    ]
    passed = 0
    for name, text, should_pass in cases:
        try:
            validate(text)
            ok = True
        except ValueError:
            ok = False
        if ok == should_pass:
            passed += 1
        else:
            print("FAIL: %s (expected %s, got %s)"
                  % (name, "pass" if should_pass else "reject",
                     "pass" if ok else "reject"))
    print("self-test: %d/%d cases as expected" % (passed, len(cases)))
    return 0 if passed == len(cases) else 1


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Write the one-line 2027 prediction to entry.txt.")
    parser.add_argument("--self-test", action="store_true",
                        help="run the gate test suite instead of writing")
    args = parser.parse_args(argv)
    if args.self_test:
        return self_test()
    return write_entry()


if __name__ == "__main__":
    sys.exit(main())
