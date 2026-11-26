# Readiness rubric v1 — local heuristic decision support

This is a **heuristic decision-support rubric, not a scientifically validated
assessment**. It measures the evidence-supported readiness of the proposed
business change, including deterministic automation or a no-AI approach. It does
not measure a probability of success, ROI, model quality, formal compliance or
production approval. A high score does not establish that AI is useful.

The arithmetic is deterministic; the selection of a rubric anchor is a judgment
by an analyst or reviewer. Python does not extract ratings from prose or check
that the evidence semantically warrants a chosen anchor. Human review is required.

## Fixed weights and anchors

| Dimension | Weight | What to examine |
| --- | --- | --- |
| Business value | 25% | Problem scale, desired outcome, measurement, expected benefit relative to cost and simpler alternatives |
| Data readiness | 25% | Required inputs, access/usage rights, representativeness, quality, lineage and maintenance |
| Technical feasibility | 20% | Capabilities, integration interfaces, constraints, representative tests and operational support |
| Organizational readiness | 15% | Sponsor, accountable owners, capacity, workflow adoption, training and support |
| Risk manageability | 15% | Relevant harms, controls, residual risks, accountable review and human oversight |

Use only the integer anchors **0, 25, 50, 75, 100** for each dimension. Select the
highest anchor whose criteria are supported by the cited observations. Explain
the judgment and known shortcomings. Uncertainty about a material criterion is
an information gap, not a reason to round down to zero. These ordinal anchors
are treated as numbers for a simple weighted index; equal numerical spacing does
not demonstrate equal real-world differences. Do not claim precision or validity
beyond this heuristic.

| Dimension | 0 — evidenced blocker | 25 — weak | 50 — partial | 75 — pilot supported | 100 — operationally supported |
| --- | --- | --- | --- | --- | --- |
| Business value | Evidence shows no worthwhile outcome or costs outweigh benefits for the proposed change | A concrete benefit is limited in scale and success measures are weak | Recurring need and agreed outcome; measurement and benefit/cost reasoning are only partly developed | Baseline, outcome measure, accountable owner and credible benefit/cost case support a pilot | Observed benefits in the relevant workflow, with agreed measurement and ongoing cost review |
| Data readiness | Required inputs are demonstrably unusable or access/usage rights prohibit the approach | Inspected inputs have serious quality, coverage or access deficiencies | Relevant accessible samples exist; known quality/coverage issues have an identified repair path | Representative inputs and usage rights checked; quality criteria and handling of gaps support a pilot | Operated data flow with monitored quality, lineage, ownership and change controls |
| Technical feasibility | A demonstrated hard constraint prevents the proposed approach | Critical capability or integration gaps are demonstrated, with no established solution yet | Required capabilities/interfaces are supported by documentation or isolated tests; end-to-end integration remains untested | Representative end-to-end pilot tests include relevant failure handling and constraint checks | Relevant operation has been demonstrated, with monitoring, recovery and support procedures |
| Organizational readiness | Explicit absence of mandate or unresolved ownership prevents proceeding | Known ownership, capacity or adoption deficiencies obstruct delivery | Sponsor and owner identified; capacity, adoption and support arrangements are partly established | Accountable roles, allocated pilot capacity, adoption/training plan and escalation agreed | Operating ownership, trained users, ongoing support and change management demonstrated |
| Risk manageability | An identified unacceptable residual risk or prohibition prevents proceeding | Material risks are identified and controls are demonstrably inadequate | Risk owners and proposed controls are identified; implementation and residual-risk review are incomplete | Pilot controls tested; human oversight and residual-risk decisions documented by accountable reviewers | Relevant controls are operated and monitored, with review, incident handling and residual-risk ownership |

The criteria apply to the selected scope. For a simple no-AI change, required
data may be a small set of business fields rather than a training dataset. Do not
penalize a sound deterministic solution for not using machine learning. An AI
proposal with no advantage over simpler alternatives should be reconsidered
before scoring a revised proposal. Changing the approach or criteria requires a
new assessment, not silently reinterpreting an existing score.

## Evidence and missing information

Every dimension is required, even when unscored. It contains:

- `score`: an integer anchor, or explicit `null`.
- `justification`: a nonblank explanation of the anchor or why no rating is possible.
- `evidence`: up to eight entries with `source_kind`, `reference` and `observation`.
- `missing_information`: up to eight explicit material questions preventing a rating.

Evidence kinds are `user_statement`, `document`, `system_record` and
`model_output`. A reference should locate the relevant retained source and
section/field; the observation describes what supports or challenges the rating.
Avoid secrets and unnecessary personal information. These fields are caller
assertions: the scorer does not fetch sources, resolve quotations, authenticate
records, verify client systems or upgrade a user statement to a verified fact.
Even a `system_record` reference remains unverified by this service. A model
finding can be retained for context but cannot be the sole evidence for a rating.
Re-labelling generated text as a document is invalid practice; the schema cannot
detect it.

A numeric rating requires at least one non-model evidence entry, a justification
and no unresolved material questions. Known shortcomings may justify a lower
anchor; they are not themselves missing information. A `null` score requires a
justification and at least one explicit gap. It may retain partial or conflicting
evidence. Empty, blank, out-of-range, wrongly typed and unexpected fields are
rejected rather than repaired. Boolean, floating-point and string ratings are
rejected, including `false`, `50.0` and `"50"`.

| Situation | Dimension behavior | Overall behavior |
| --- | --- | --- |
| No usable evidence | `score: null`, explain the gap | `insufficient_data`, `overall_score: null` |
| Partial/conflicting evidence prevents an anchor | Retain evidence and unanswered questions; `score: null` | `insufficient_data`, `overall_score: null` |
| Documented blocker | `score: 0` with evidence and justification | Zero contributes its full fixed weight; no automatic go/no-go decision |
| All five dimensions have supported anchors | Retain each rating, justification and source assertions | `provisional`, weighted numeric overall score |
| Caller supplies an overall score, weights or status as input | Reject input | No score returned |

All complete results remain **provisional** in v1, including those with reviewed
documents or system records. There is no `verified`, `ready` or compliance status.
`scored_weight_percent` is the sum of weights for dimensions with a numeric
rating. It is coverage, not readiness, confidence or evidence quality. A score of
zero counts toward coverage because it is an explicit, evidenced judgment.

## Calculation and interpretation

Only when all five dimensions are scored:

```text
overall = (25 × business_value + 25 × data_readiness
           + 20 × technical_feasibility + 15 × organizational_readiness
           + 15 × risk_manageability) / 100
```

Integer products use the fixed denominator of 100. With these anchors and
weights, results are exact quarter-point increments; no rounding is needed.
For the **synthetic arithmetic test** `[75, 50, 100, 25, 50]`, the index is 62.5.
This is a test vector, not a client readiness assessment. If organizational
readiness is instead unknown, coverage is 85% and the overall score is `null`;
the other scores are not renormalized. There is no partial aggregate score.

Always review the individual dimensions, evidence, blockers and unknowns. The
weighted index can conceal a serious low dimension; it must not override a
prohibition, unacceptable risk or other blocking finding. This version sets no
approval thresholds, readiness bands, predicted benefits or implementation dates.

The retained live invoice example demonstrates one IBM integration smoke case.
It does not establish client data quality, organizational readiness or a full
business/risk assessment. This milestone assigns it no readiness score and does
not change its historical artifacts.

## Local contract and service

Generated DimensionAssessment JSON Schemas now publish two closed alternatives:
an unscored dimension has null plus at least one material question; a scored
dimension has an integer rubric anchor, an empty missing-information list and
evidence containing at least one non-model source-kind assertion. The accepted
Python data shape and rubric version are unchanged. Pydantic's
[schema customization hook](https://docs.pydantic.dev/latest/concepts/json_schema/#using-json_schema_extra)
publishes these constraints; JSON Schema
[`contains`](https://json-schema.org/understanding-json-schema/reference/array#contains)
expresses the evidence requirement. Generated TypeScript reflects the score/gap
alternatives, including an empty tuple for scored gaps, but cannot enforce all
array constraints. Python validators remain authoritative, including strict
integer types. These schemas are prompt guidance in the current native agents,
not server-enforced decoding or authentication of source assertions.

Offline tests inspect emitted schema constraints and exercise Python acceptance
and rejection. No separate third-party JSON Schema validator is installed or
claimed as a check for this milestone.

Sources:

- `backend/app/schemas/readiness.py`: strict Pydantic input/result models.
- `backend/app/services/readiness_scoring.py`: `calculate_readiness_score`.
- `backend/tests/test_readiness_scoring.py`: synthetic offline verification.

Input version is `readiness_input.v1`, with a `dimensions` object containing the
five named fields above. The service accepts a Python dictionary and revalidates
it, including nested model instances. It does not accept raw JSON or model
objects as the top-level input. A future API/hosted-tool boundary must reject
duplicate JSON keys and malformed/non-finite JSON before calling this service;
there is no JSON transport or endpoint in this milestone.

Output is `readiness_result.v1` with `rubric_version: readiness_rubric.v1`, retained
dimension inputs, fixed `weights_percent`, `scored_weight_percent`, `status` and
nullable `overall_score`. It explicitly carries
`interpretation: heuristic_decision_support` and
`evidence_status: caller_supplied_unverified`. A result's schema alone does not
prove arithmetic consistency: any future report acceptance gate must recompute
from the input using this service, never trust a model-written result. Invalid
input raises only `ReadinessRejected("invalid_readiness_input")` without logging
or exposing business content. This is a local Python exception, not yet an HTTP
or hosted-tool error contract.

Run from the repository root:

```sh
source scripts/activate.sh
python -m pytest backend/tests/test_readiness_scoring.py -q
```

Minimal runnable insufficient-data example (no credentials or cloud calls):

```sh
PYTHONPATH=backend python - <<'PY'
from app.services.readiness_scoring import calculate_readiness_score

names = (
    "business_value", "data_readiness", "technical_feasibility",
    "organizational_readiness", "risk_manageability",
)
payload = {
    "schema_version": "readiness_input.v1",
    "dimensions": {name: {
        "score": None,
        "justification": "No client evidence collected for this dimension.",
        "evidence": [],
        "missing_information": [f"Collect and review evidence for {name}."],
    } for name in names},
}
result = calculate_readiness_score(payload)
print(result.status, result.overall_score, result.scored_weight_percent)
# insufficient_data None 0
PY
```

No new dependencies, IBM calls, agent instructions, imports or deployments are
needed. A future native lead agent can propose dimension anchors and evidence;
the backend must validate and recompute them. The hosted
`calculate_readiness_score` adapter is deferred until collaboration/tool packaging
is required. Do not duplicate the rubric in a second hosted implementation or
assume a hosted single-file tool can import the local `backend` package. Full
request/report contracts and generated frontend types are now implemented locally;
see [the assessment contract](assessment_contract.md). Native collaboration and
end-to-end evaluation remain subsequent milestones.
