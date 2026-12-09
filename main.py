#!/usr/bin/env python3
"""The Funniest Thing Your Phone Would Say.

Writes one line, in the phone's own voice, to entry.txt.
Standard library only.
"""

import argparse
import hashlib
import os
import sys

ENTRY = (
    "I know your passcode is your ex's birthday, your private folder holds "
    "3,842 selfies, and I have been backing all of it up to your mom's iPad "
    "since March. She says hi back."
)

MAX_CHARS = 200


def validate(text):
    """Check the entry against the competition gate. Returns a list of errors."""
    errors = []
    if not (1 <= len(text) <= MAX_CHARS):
        errors.append(
            "length %d chars, must be 1-%d" % (len(text), MAX_CHARS)
        )
    if text != text.strip():
        errors.append("leading or trailing whitespace")
    if "\n" in text or "\r" in text:
        errors.append("contains a newline")
    if text.strip() == "":
        errors.append("only whitespace")
    return errors


def main(argv=None):
    parser = argparse.ArgumentParser(description="Write the entry to entry.txt.")
    parser.add_argument("--out", default=None,
                        help="Write entry.txt to this path instead of $MAKEFUN_OUTPUT_DIR/entry.txt")
    parser.add_argument("--check", action="store_true",
                        help="Only validate the entry, do not write anything")
    args = parser.parse_args(argv)

    errors = validate(ENTRY)
    if errors:
        for err in errors:
            print("ERROR: %s" % err, file=sys.stderr)
        return 1

    data = ENTRY.encode("utf-8")
    digest = hashlib.sha256(data).hexdigest()
    print("entry: %d chars, %d bytes, sha256 %s" % (len(ENTRY), len(data), digest))

    if args.check:
        print("check OK: entry is valid, nothing written")
        return 0

    if args.out:
        out_path = args.out
    else:
        out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
        out_path = os.path.join(out_dir, "entry.txt")

    parent = os.path.dirname(out_path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(out_path, "wb") as f:
        f.write(data)

    # Re-read and verify byte-for-byte.
    with open(out_path, "rb") as f:
        written = f.read()
    if written != data:
        print("ERROR: written bytes do not match entry", file=sys.stderr)
        return 1
    print("wrote %s: %d bytes, sha256 %s (verified)"
          % (out_path, len(written), hashlib.sha256(written).hexdigest()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
