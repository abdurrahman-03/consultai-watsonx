"""Generate local native collaboration prompt contracts; never import agents."""

import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from pydantic import TypeAdapter

from app.schemas.collaboration import (
    AssessmentDraftV2, BusinessAnalystContribution, CollaborationFailure, RiskAnalystContribution,
)
from app.schemas.request import AssessmentRequest


def replace_block(content: str, name: str, body: str) -> str:
    begin = f"  BEGIN GENERATED {name}\n"
    end = f"  END GENERATED {name}\n"
    if content.count(begin) != 1 or content.count(end) != 1:
        raise ValueError("Expected exactly one generated prompt block")
    before, rest = content.split(begin)
    _, after = rest.split(end)
    indented = "\n".join("  " + line if line else "" for line in body.splitlines()) + "\n"
    return before + begin + indented + end + after


def generated_files() -> dict[Path, str]:
    business = BusinessAnalystContribution.model_json_schema()
    risk = RiskAnalystContribution.model_json_schema()
    lead = TypeAdapter(AssessmentDraftV2 | CollaborationFailure).json_schema()
    schemas = {
        "business_analysis": business,
        "risk_analysis": risk,
        "lead_response": lead,
    }
    files = {
        ROOT / f"orchestrate/contracts/{name}.schema.json": json.dumps(schema, indent=2) + "\n"
        for name, schema in schemas.items()
    }
    # One human-maintained rubric source for every prompt, including evidence rules.
    rubric_source = (ROOT / "docs/scoring_rubric.md").read_text()
    marker = "## Calculation and interpretation\n"
    if rubric_source.count(marker) != 1:
        raise ValueError("Expected the canonical rubric section boundary")
    rubric = rubric_source.split(marker)[0].rstrip()
    prompts = {
        "business_analyst": [("BUSINESS ANALYSIS SCHEMA", business)],
        "risk_analyst": [("RISK ANALYSIS SCHEMA", risk)],
        "lead_consultant": [
            ("ASSESSMENT REQUEST SCHEMA", AssessmentRequest.model_json_schema()),
            ("LEAD RESPONSE SCHEMA", lead),
        ],
    }
    for name, blocks in prompts.items():
        path = ROOT / f"orchestrate/agents/{name}.yaml"
        content = path.read_text()
        for title, schema in blocks:
            content = replace_block(content, title, json.dumps(schema, separators=(",", ":")))
        files[path] = replace_block(content, "READINESS RUBRIC", rubric)
    return files


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Check schema/prompt/rubric drift without writing")
    args = parser.parse_args()
    expected = generated_files()
    if args.check:
        if any(not path.exists() or path.read_text() != text for path, text in expected.items()):
            print("FAIL: regenerate with python scripts/sync_collaboration_contracts.py")
            return 1
        print("PASS: collaboration schemas, native prompts and canonical rubric agree")
    else:
        for path, text in expected.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)
        print("Updated local collaboration contracts/prompts; no agent imports or cloud calls")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
