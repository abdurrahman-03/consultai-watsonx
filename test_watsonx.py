import argparse
import json
import os
import sys
import time
from pathlib import Path

from dotenv import load_dotenv
from pydantic import ValidationError

from ibm_watsonx_ai.foundation_models import ModelInference

sys.path.insert(0, str(Path(__file__).resolve().parent / "backend"))
from app.schemas.feasibility_probe import FeasibilityProbe


def main() -> None:
    parser = argparse.ArgumentParser(description="Live watsonx.ai inference smoke test")
    parser.add_argument("--structured", action="store_true", help="Request and validate a JSON feasibility result")
    args = parser.parse_args()
    load_dotenv(Path(__file__).resolve().parent / "backend" / ".env")
    required = ("WATSONX_MODEL_ID", "WATSONX_PROJECT_ID", "WATSONX_URL", "WATSONX_API_KEY")
    missing = [name for name in required if not os.environ.get(name, "").strip()]
    if missing:
        raise SystemExit("Configure backend/.env first. Missing: " + ", ".join(missing))

    model_id = os.environ["WATSONX_MODEL_ID"]
    model = ModelInference(
        model_id=model_id,
        project_id=os.environ["WATSONX_PROJECT_ID"],
        credentials={
            "url": os.environ["WATSONX_URL"],
            "apikey": os.environ["WATSONX_API_KEY"],
        },
    )
    prompt = (
        "A retailer wants to email customers seven days after an invoice "
        "becomes overdue. Recommend an approach and explain in two "
        "sentences whether AI is needed."
    )
    if args.structured:
        prompt += (
            " Return only one JSON object matching this JSON Schema. "
            "Do not include Markdown fences, commentary or extra properties. "
            "Identify missing information without inventing facts. Schema: "
            + json.dumps(FeasibilityProbe.model_json_schema())
        )
    started = time.perf_counter()
    response = model.chat(
        messages=[{
            "role": "user",
            "content": prompt,
        }],
        params={"max_tokens": 600 if args.structured else 150},
    )
    elapsed = time.perf_counter() - started
    try:
        choice = response["choices"][0]
        content = choice["message"]["content"]
        if choice.get("finish_reason") == "length":
            raise SystemExit("FAIL: model response was truncated; no valid result accepted.")
        if not isinstance(content, str) or not content.strip():
            raise ValueError("Empty or non-text response")
    except (KeyError, IndexError, TypeError, ValueError):
        raise SystemExit("FAIL: IBM returned an unexpected chat response shape.") from None
    print(f"Model: {model_id}")
    print(f"Inference latency: {elapsed:.2f}s")
    if not args.structured:
        print(content)
        return
    try:
        result = FeasibilityProbe.model_validate_json(content)
    except ValidationError:
        raise SystemExit(
            "FAIL: model output was not valid JSON matching the required schema. "
            "No content was repaired or substituted."
        ) from None
    print(result.model_dump_json(indent=2))
    print("PASS: structured JSON schema validation")
    if result.ai_required or result.recommended_approach != "deterministic_automation":
        raise SystemExit("FAIL: the fixed-rule invoice scenario should use deterministic automation.")
    print("PASS: no-AI scenario recommendation")


if __name__ == "__main__":
    main()
