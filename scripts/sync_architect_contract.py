"""Generate the prompt's JSON Schema from Pydantic; --check detects drift offline."""

import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
from app.schemas.architect_synthesis import ArchitectSynthesisV2

BEGIN = "  BEGIN GENERATED ARCHITECT SYNTHESIS SCHEMA\n"
END = "  END GENERATED ARCHITECT SYNTHESIS SCHEMA\n"


def generated_files() -> dict[Path, str]:
    schema = ArchitectSynthesisV2.model_json_schema()
    agent_path = ROOT / "orchestrate/agents/solution_architect.yaml"
    agent = agent_path.read_text()
    if agent.count(BEGIN) != 1 or agent.count(END) != 1:
        raise ValueError("Expected one generated-schema block in architect instructions")
    before, rest = agent.split(BEGIN)
    _, after = rest.split(END)
    return {
        ROOT / "orchestrate/contracts/architect_synthesis.schema.json": json.dumps(schema, indent=2) + "\n",
        agent_path: before + BEGIN + "  " + json.dumps(schema, separators=(",", ":")) + "\n" + END + after,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Fail if generated schema or prompt is stale; write nothing")
    args = parser.parse_args()
    expected = generated_files()
    if args.check:
        stale = [path for path, content in expected.items() if not path.exists() or path.read_text() != content]
        if stale:
            print("FAIL: regenerate the architect contract with python scripts/sync_architect_contract.py")
            return 1
        print("PASS: Pydantic schema, JSON artifact and architect prompt agree")
    else:
        for path, content in expected.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content)
        print("Updated local architect contract and embedded schema; no cloud requests made")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
