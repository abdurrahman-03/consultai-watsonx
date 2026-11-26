"""Shared bounded JSON acceptance for consulting and specialist contracts."""

import json

from app.services.synthesis_validation import SynthesisRejected, parse_json_object


class ContractJsonRejected(ValueError):
    """Static error code without untrusted document content."""


def parse_contract_json(content: str) -> dict:
    if not isinstance(content, str):
        raise ContractJsonRejected("invalid_json")
    try:
        document = parse_json_object(content, max_bytes=256_000)
        pending = [(document, 0)]
        while pending:
            value, depth = pending.pop()
            if depth > 32:
                raise ValueError("JSON nesting limit")
            if isinstance(value, dict):
                pending.extend((item, depth + 1) for item in value.values())
            elif isinstance(value, list):
                pending.extend((item, depth + 1) for item in value)
        # Also reject exponent overflow and escaped lone UTF-8 surrogates.
        json.dumps(document, allow_nan=False, ensure_ascii=False).encode("utf-8")
        return document
    except SynthesisRejected as exc:
        raise ContractJsonRejected(str(exc)) from None
    except (ValueError, RecursionError):
        raise ContractJsonRejected("invalid_json") from None
