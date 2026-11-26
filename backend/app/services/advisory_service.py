"""Advisory display boundary, separate from strict evidence/report acceptance."""

import json
from pathlib import Path
from uuid import uuid4

from pydantic import ValidationError

from app.schemas.architect_synthesis import ArchitectSynthesis, ArchitectSynthesisV2, CaseInput
from app.schemas.request import AssessmentRequest
from app.services.orchestrate_client import UpstreamError
from app.services.synthesis_validation import parse_json_object, SynthesisRejected, load_evidence, validate_synthesis

RESULTS = Path(__file__).resolve().parents[3] / 'evaluation' / 'results'


def case_from_request(request: AssessmentRequest) -> CaseInput:
    # Explicit mapping: no optional input is silently folded into facts.
    return CaseInput(industry=request.industry, business_problem=request.business_problem,
                     objectives=request.desired_outcome, available_data=request.available_data or '',
                     constraints=request.constraints or '')


def parse_advisory(text: str, case: CaseInput):
    try:
        document = parse_json_object(text, max_bytes=64_000)
        model = {'architect_synthesis.v1': ArchitectSynthesis,
                 'architect_synthesis.v2': ArchitectSynthesisV2}.get(str(document.get('schema_version')))
        if model is None:
            raise ValueError()
        result = model.model_validate(document)
        if result.supplied_facts.model_dump(exclude={'verification'}) != case.model_dump():
            raise ValueError()
        return result
    except (ValidationError, ValueError, SynthesisRejected, TypeError):
        raise UpstreamError('invalid_architect_output') from None


def build_advisory(run: dict, case: CaseInput) -> dict:
    try:
        message = run['result']['result']['data']['message']
        content = message['content']
        if isinstance(content, list):
            if not content or any(x.get('response_type', 'text') != 'text' for x in content):
                raise ValueError()
            content = ''.join(x['text'] for x in content)
        if not isinstance(content, str):
            raise ValueError()
    except (KeyError, TypeError, ValueError, AttributeError):
        raise UpstreamError('invalid_upstream_response') from None
    synthesis = parse_advisory(content, case)
    validation = {'schema': 'passed', 'intake_match': 'passed',
                  'independent_tool_evidence': 'not_collected',
                  'strict_source_policy_acceptance': 'not_evaluated'}
    tool_summary = None
    # Only consume the actual documented step-history representation. No extraction
    # from agent narration, no invented tool output, and no historical substitution.
    try:
        history = message.get('step_history') or []
        if not isinstance(history, list):
            raise TypeError()
        steps = [d for h in history for d in h.get('step_details', [])]
        calls = [t for d in steps if d.get('type') == 'tool_calls'
                 for t in d.get('tool_calls', []) if t.get('name') == 'assess_ai_feasibility']
        outputs = [d for d in steps if d.get('type') == 'tool_response'
                   and d.get('name') == 'assess_ai_feasibility']
    except (TypeError, AttributeError):
        raise UpstreamError('invalid_upstream_response') from None
    if calls or outputs:
        try:
            if len(calls) != 1 or len(outputs) != 1:
                raise SynthesisRejected('ambiguous_tool_evidence')
            output = outputs[0]['content']
            output = parse_json_object(output) if isinstance(output, str) else output
            evidence = load_evidence(json.dumps({'input': calls[0]['args'], 'output': output}))
            if evidence.input != case:
                raise SynthesisRejected('tool_intake_mismatch')
            policy = ('invoice_reminders' if 'invoice' in case.business_problem.lower()
                      and 'remind' in (case.business_problem + ' ' + case.objectives).lower() else 'general')
            validate_synthesis(content, evidence, policy=policy)
        except (SynthesisRejected, KeyError, TypeError, ValueError):
            raise UpstreamError('invalid_architect_source_policy') from None
        validation['independent_tool_evidence'] = 'provider_run_steps_collected'
        validation['strict_source_policy_acceptance'] = 'passed_' + policy
        tool_summary = {'source': evidence.output.source, 'model_id': evidence.output.model_id,
                        'invocation_id': evidence.output.invocation_id,
                        'reported_tool_latency_ms': evidence.output.latency_ms}
    return {
        'assessment_id': str(uuid4()), 'mode': 'generated_advisory',
        'synthesis': synthesis.model_dump(),
        'validation': validation,
        'tool_execution': tool_summary,
        'runtime': {'agent_name': 'Untitled_Agent_1_8781x2', 'run_id': run['run_id'],
                    'trace_id': run['result'].get('trace_id'),
                    'thread_id': run.get('thread_id'), 'elapsed_ms': run['elapsed_ms'],
                    'environment': 'provider_default_not_independently_verified'},
        'review_notes': [
            'Generated advice requires human review and confirmation with the client.',
            'Schema and intake matching do not verify tool execution, source truth, or semantic accuracy.',
            ('Actual same-run tool arguments/output were collected from the provider and matched against intake and architect findings.'
             if tool_summary else 'Granite metadata is an agent assertion until checked against separate same-run tool evidence.'),
            'This advisory is not an accepted consolidated multi-agent report or a readiness score.'
        ],
    }


def recorded_advisory() -> dict:
    evidence = load_evidence((RESULTS / 'retail_invoice_live_v2_01_tool.json').read_text())
    text = (RESULTS / 'retail_invoice_live_v2_01_response.json').read_text()
    synthesis = validate_synthesis(text, evidence, policy='invoice_reminders')
    review = json.loads((RESULTS / 'retail_invoice_live_v2_01_review.json').read_text())
    return {
        'assessment_id': 'recorded-retail-invoice-live-v2-01', 'mode': 'recorded_result',
        'synthesis': synthesis.model_dump(),
        'validation': {'schema': 'passed', 'intake_match': 'passed',
                       'independent_tool_evidence': 'user_provided_historical_record',
                       'strict_source_policy_acceptance': 'passed_against_supplied_record'},
        'runtime': {'agent_name': 'Untitled_Agent_1_8781x2', 'run_id': None,
                    'thread_id': None, 'elapsed_ms': None,
                    'environment': 'live_reported_by_user_2026-11-25'},
        'review_notes': [review['provenance'],
            'Recorded result for one synthetic scenario. Loading this makes no IBM call and does not assess your edited intake.',
            'Client report acceptance was not established. Confirm partial-payment/dispute states and refine KPI event definitions.',
            'No numeric readiness score or consolidated multi-agent report is accepted.'
        ],
    }
