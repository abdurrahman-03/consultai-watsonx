"""Small portfolio API. Synthetic recorded demo is always separate from generation."""

import logging
from uuid import uuid4
from time import monotonic

from fastapi import APIRouter, HTTPException, Request, Response

from app.config import Settings
from app.schemas.request import AssessmentRequest
from app.services.advisory_service import build_advisory, case_from_request, recorded_advisory
from app.services.orchestrate_client import OrchestrateClient, UpstreamError

router = APIRouter(prefix='/api')
logger = logging.getLogger('consultai.assessments')

EXAMPLE = AssessmentRequest(
    schema_version='assessment_request.v1', industry='Retail',
    business_problem='Staff manually email customers seven days after an invoice becomes overdue.',
    desired_outcome='Reduce manual work involved in sending invoice reminders.',
    available_data='Invoice dates, payment status and customer email addresses. The availability of explicit due dates or payment terms has not been verified.',
)


@router.get('/examples')
def examples():
    return [{'id': 'retail-invoices', 'label': 'Synthetic retail invoice reminders',
             'input': EXAMPLE.model_dump()}]


@router.get('/runtime')
def runtime():
    s = Settings()
    return {'generation_enabled': s.wxo_enable_assessments,
            'configuration_present': bool(s.wxo_instance_url and s.wxo_api_key),
            'connectivity': 'not_checked_by_this_endpoint',
            'recorded_result_available': True}


@router.get('/recorded-assessment')
def recorded():
    return recorded_advisory()


@router.post('/assess')
async def assess(intake: AssessmentRequest, request: Request, response: Response):
    request_id = str(uuid4())
    response.headers['X-Request-ID'] = request_id
    # The reduced workspace deliberately supports the five original tool fields.
    unsupported = intake.model_dump(exclude_none=True, exclude={
        'schema_version', 'industry', 'business_problem', 'desired_outcome', 'available_data', 'constraints'})
    if unsupported:
        raise HTTPException(422, detail={'code': 'unsupported_optional_fields', 'request_id': request_id})
    client = getattr(request.app.state, 'orchestrate_client', None) or OrchestrateClient(Settings())
    start = monotonic()
    try:
        case = case_from_request(intake)
        run = await client.assess(case)
        result = build_advisory(run, case)
        logger.info('assessment_complete request_id=%s duration_ms=%s', request_id, round((monotonic()-start)*1000))
        return result
    except UpstreamError as e:
        logger.warning('assessment_failed request_id=%s code=%s', request_id, e.code)
        raise HTTPException(e.status, detail={'code': e.code, 'request_id': request_id},
                            headers={'X-Request-ID': request_id}) from None
