"""Check the exact files named by a saved EditionReceipt comparison."""

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("receipt", type=Path, help="saved EditionReceipt JSON report")
    parser.add_argument("isbn", help="requested ebook ISBN exactly as shown in the report")
    parser.add_argument("onix", type=Path, help="ONIX file for the handoff")
    parser.add_argument("epub", type=Path, help="EPUB file for the handoff")
    args = parser.parse_args()

    try:
        report = json.loads(args.receipt.read_text(encoding="utf-8"))
        pairs = [pair for pair in report["pairs"] if pair["requested_isbn"] == args.isbn]
        if len(pairs) != 1:
            raise ValueError(f"expected one receipt pair for ISBN {args.isbn}; found {len(pairs)}")
        expected = {kind: pairs[0]["inputs"][kind]["sha256"] for kind in ("onix", "epub")}
        if any(not re.fullmatch(r"[0-9a-f]{64}", digest) for digest in expected.values()):
            raise ValueError("expected a complete SHA-256 hash for each input")
        matches = {
            kind: sha256(path) == expected[kind]
            for kind, path in (("onix", args.onix), ("epub", args.epub))
        }
    except (KeyError, OSError, TypeError, ValueError) as error:
        print(f"Unable to verify both files: {error}", file=sys.stderr)
        return 2

    for kind, match in matches.items():
        status = "MATCH" if match else "DIFFERENT BYTES"
        print(f"{kind.upper()}: {status}")
    return 0 if all(matches.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
