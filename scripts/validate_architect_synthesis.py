"""Offline validator: no .env loading, SDK imports, inference or output repair."""

import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))
from app.services.synthesis_validation import SynthesisRejected, load_evidence, validate_synthesis


def read_document(path: Path) -> str:
    with path.open("rb") as source:
        content = source.read(100_001)
    if len(content) > 100_000:
        raise SynthesisRejected("document_too_large")
    return content.decode("utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate saved architect JSON against saved execution evidence, entirely offline")
    parser.add_argument("--response", type=Path, required=True, help="Final architect JSON file")
    parser.add_argument("--evidence", type=Path, required=True, help="JSON record containing actual tool input and successful output")
    parser.add_argument("--policy", choices=("general", "invoice_reminders"), required=True, help="Caller-selected checks; not chosen by the model")
    args = parser.parse_args()
    try:
        evidence = load_evidence(read_document(args.evidence))
        validate_synthesis(read_document(args.response), evidence, policy=args.policy)
    except SynthesisRejected as exc:
        print(f"FAIL: {exc}. No content repaired or substituted.")
        return 1
    except (OSError, UnicodeError):
        print("FAIL: unreadable_document. No file content printed.")
        return 1
    print("PASS: structure, source matching and selected policy checks. Human semantic review still required.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
