import asyncio
import copy
import json
from pathlib import Path

import httpx
import pytest

from app.api import EXAMPLE
from app.config import Settings
from app.main import app
from app.services.advisory_service import case_from_request
from app.services.orchestrate_client import ARCHITECT_ID, OrchestrateClient

RESULTS = Path(__file__).resolve().parents[2] / 'evaluation/results'
SYNTHESIS = json.loads((RESULTS / 'retail_invoice_live_v2_01_response.json').read_text())


def run_request(payload=None, handler=None, **settings):
    async def send():
        app.state.orchestrate_client = OrchestrateClient(Settings(
            wxo_enable_assessments=True, wxo_instance_url='https://api.eu-de.watson-orchestrate.cloud.ibm.com/instances/test',
            wxo_api_key='private-test-key', wxo_agent_id=ARCHITECT_ID, wxo_poll_seconds=0, **settings),
            transport=httpx.MockTransport(handler or good_handler))
        try:
            async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url='http://test') as c:
                return await c.post('/api/assess', json=payload if payload is not None else EXAMPLE.model_dump())
        finally:
            del app.state.orchestrate_client
    return asyncio.run(send())


def good_handler(r):
    if 'identity/token' in str(r.url):
        return httpx.Response(200, json={'access_token': 'private-token'})
    assert r.headers['authorization'] == 'Bearer private-token'
    if '/agents/' in str(r.url):
        return httpx.Response(200, json={'name': 'Untitled_Agent_1_8781x2'})
    if r.method == 'POST':
        body=json.loads(r.content)
        assert body['agent_id'] == ARCHITECT_ID
        assert body['capture_logs'] is False
        return httpx.Response(200, json={'run_id': '11111111-1111-4111-8111-111111111111', 'thread_id': 'thread'})
    return httpx.Response(200, json={'status': 'completed', 'result': {'data': {'message': {'content': [{'text': json.dumps(SYNTHESIS)}]}}}})


def test_advisory_preserves_existing_schema_but_never_claims_source_acceptance():
    r = run_request()
    assert r.status_code == 200
    d=r.json()
    assert d['synthesis'] == SYNTHESIS
    assert d['mode'] == 'generated_advisory'
    assert d['validation']['strict_source_policy_acceptance'] == 'not_evaluated'
    assert d['validation']['independent_tool_evidence'] == 'not_collected'
    assert r.headers['x-request-id']
    assert 'private-' not in r.text


@pytest.mark.parametrize('payload', [{}, {**EXAMPLE.model_dump(), 'business_problem': ' ' * 20},
    {**EXAMPLE.model_dump(), 'industry': 'unknown'}, {**EXAMPLE.model_dump(), 'notes': 'unsupported'}])
def test_invalid_request_never_calls_ibm(payload):
    def handler(r):
        pytest.fail('No IBM call expected')
    assert run_request(payload, handler).status_code == 422


@pytest.mark.parametrize('status,code', [(401, 'ibm_authentication_or_permission_failed'),
    (403, 'ibm_authentication_or_permission_failed'), (429, 'ibm_rate_or_allowance_limit'), (500, 'ibm_upstream_error')])
def test_upstream_errors_are_redacted_without_retry(status, code):
    calls=[]
    def handler(r):
        calls.append(r)
        return httpx.Response(status, text='private-secret provider detail')
    r=run_request(handler=handler)
    assert r.status_code in (502,503)
    assert r.json()['detail']['code'] == code
    assert len(calls)==1
    assert 'private-secret' not in r.text


def test_network_and_timeout_errors():
    for error, code, status in [(httpx.ConnectError, 'ibm_connection_failed',502),
                                (httpx.ReadTimeout,'upstream_timeout',504)]:
        def handler(r):
            raise error('private-secret',request=r)
        r=run_request(handler=handler)
        assert r.status_code == status
        assert r.json()['detail']['code'] == code
        assert 'private-secret' not in r.text


def test_failed_run_and_invalid_output():
    for data,code in [({'status':'failed'}, 'orchestrate_run_failed'),
        ({'status':'completed','result':{'data':{'message':{'content':'```bad```'}}}},'invalid_architect_output')]:
        def handler(r):
            if r.method=='GET' and '/runs/' in str(r.url):
                return httpx.Response(200,json=data)
            return good_handler(r)
        r=run_request(handler=handler)
        assert r.status_code==502
        assert r.json()['detail']['code']==code


def test_altered_intake_is_rejected():
    changed=copy.deepcopy(SYNTHESIS)
    changed['supplied_facts']['business_problem']='Changed business problem here'
    def handler(r):
        if r.method=='GET' and '/runs/' in str(r.url):
            return httpx.Response(200,json={'status':'completed','result':{'data':{'message':{'content':json.dumps(changed)}}}})
        return good_handler(r)
    assert run_request(handler=handler).json()['detail']['code']=='invalid_architect_output'


def test_recorded_endpoint_is_explicit_and_does_not_generate():
    async def get():
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),base_url='http://test') as c:
            return await c.get('/api/recorded-assessment')
    r=asyncio.run(get())
    assert r.status_code==200
    assert r.json()['mode']=='recorded_result'
    assert r.json()['synthesis']==SYNTHESIS


def test_provider_evidence_is_matched_and_strict_invoice_policy_enforced():
    evidence=json.loads((RESULTS/'retail_invoice_live_v2_01_tool.json').read_text())
    def handler(r):
        response=good_handler(r)
        if r.method=='GET' and '/runs/' in str(r.url):
            d=response.json()
            d['result']['data']['message']['step_history']=[
                {'step_details':[{'type':'tool_calls','tool_calls':[{'name':'assess_ai_feasibility','args':evidence['input']}]}]},
                {'step_details':[{'type':'tool_response','name':'assess_ai_feasibility','content':json.dumps(evidence['output'])}]}]
            return httpx.Response(200,json=d)
        return response
    r=run_request(handler=handler)
    assert r.status_code==200
    assert r.json()['validation']['strict_source_policy_acceptance']=='passed_invoice_reminders'
    assert r.json()['validation']['independent_tool_evidence']=='provider_run_steps_collected'
    assert r.json()['tool_execution']['invocation_id']==evidence['output']['invocation_id']
    evidence['output']['invocation_id']='22222222-2222-4222-8222-222222222222'
    r=run_request(handler=handler)
    assert r.status_code==502
    assert r.json()['detail']['code']=='invalid_architect_source_policy'


def test_polling_has_total_deadline_without_duplicate_inference():
    count=0
    async def forever(r):
        nonlocal count
        if r.method=='POST' and str(r.url).endswith('/runs'):
            count+=1
        if r.method=='GET' and '/runs/' in str(r.url):
            await asyncio.sleep(.1)
            return httpx.Response(200,json={'status':'running'})
        return good_handler(r)
    r=run_request(handler=forever,wxo_timeout_seconds=1)
    assert r.status_code==504
    assert count==1


def test_malformed_step_history_is_a_redacted_upstream_failure():
    def handler(r):
        response=good_handler(r)
        if r.method=='GET' and '/runs/' in str(r.url):
            d=response.json();d['result']['data']['message']['step_history']=['invalid']
            return httpx.Response(200,json=d)
        return response
    r=run_request(handler=handler)
    assert r.status_code==502
    assert r.json()['detail']['code']=='invalid_upstream_response'
