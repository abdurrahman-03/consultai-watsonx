import { useEffect, useState } from 'react';
import type { FormEvent } from 'react';
import { Alert, Badge, Button, Card, Form, Spinner } from 'react-bootstrap';
import axios from 'axios';
import { api } from './services/api';
import { download } from './services/export';
import type { AssessmentRequest } from './types/assessment.generated';
import type { Advisory } from './types/advisory';
import './styles.css';

const industries: AssessmentRequest['industry'][] = ['Energy and Utilities', 'Banking and Finance', 'Healthcare', 'Retail', 'Manufacturing', 'Government', 'IT', 'Logistics', 'Other'];
const empty: AssessmentRequest = { schema_version: 'assessment_request.v1', industry: 'Retail', business_problem: '', desired_outcome: '', available_data: null, constraints: null };
const errors: Record<string, string> = {
  assessments_disabled: 'Generation is disabled. Enable it on the backend after checking IBM access and allowance, or open the recorded result.',
  ibm_configuration_missing: 'IBM configuration is missing on the backend. Check backend/.env.',
  ibm_authentication_or_permission_failed: 'IBM authentication or permission was rejected. Check the server-side key and instance access.',
  ibm_rate_or_allowance_limit: 'IBM reported a rate or allowance limit. Check the account before trying again.',
  ibm_connection_failed: 'The backend could not connect to IBM. Check network access and the configured instance.',
  upstream_timeout: 'IBM did not finish within the time limit. The upstream run may still continue; check Orchestrate before resubmitting.',
  invalid_architect_output: 'The architect output failed structure or intake checks. No result was repaired or substituted.',
  invalid_architect_source_policy: 'The output failed source or policy validation against its actual tool record. No result was repaired or substituted.',
  orchestrate_run_failed: 'Orchestrate could not complete the assessment. Check the hosted run before resubmitting.',
};
const words = (s: string) => s.replaceAll('_', ' ');
function Items({ items }: { items: string[] }) {
  return items.length ? <ul className="report-list">{items.map((s, i) => <li key={i}>{s}</li>)}</ul> : <p className="text-secondary">None supplied. Confirm during discovery.</p>;
}

export default function App() {
  const [intake, setIntake] = useState<AssessmentRequest>(empty);
  const [result, setResult] = useState<Advisory | null>(null);
  const [busy, setBusy] = useState<'generate' | 'recorded' | 'example' | null>(null);
  const [error, setError] = useState('');
  const [runtime, setRuntime] = useState<{ generation_enabled: boolean; configuration_present: boolean } | null>(null);
  useEffect(() => { api.get('/api/runtime').then(r => setRuntime(r.data)).catch(() => setError('Cannot reach FastAPI. Start the backend at http://localhost:8000.')); }, []);
  const change = (key: keyof AssessmentRequest, value: string) => {
    setIntake(prev => ({ ...prev, [key]: ['available_data', 'constraints'].includes(key) ? value || null : value }));
    setResult(null); setError('');
  };
  function showError(e: unknown) {
    if (axios.isAxiosError(e)) {
      const detail = e.response?.data?.detail;
      const code = detail?.code;
      const message = e.response?.status === 422 ? 'Check the required fields and field lengths.' : errors[code] || 'The request failed. Check that FastAPI is running and inspect the server configuration.';
      setError(message + (detail?.request_id ? ` Reference: ${detail.request_id}` : ''));
    } else setError('The result could not be loaded.');
  }
  async function example() {
    setBusy('example'); setError(''); setResult(null);
    try { const r = await api.get('/api/examples'); setIntake(r.data[0].input); } catch (e) { showError(e); } finally { setBusy(null); }
  }
  async function recorded() {
    setBusy('recorded'); setError(''); setResult(null);
    try { const r = await api.get<Advisory>('/api/recorded-assessment'); setResult(r.data); } catch (e) { showError(e); } finally { setBusy(null); }
  }
  async function submit(e: FormEvent) {
    e.preventDefault(); setBusy('generate'); setError(''); setResult(null);
    try { const r = await api.post<Advisory>('/api/assess', intake); setResult(r.data); } catch (e) { showError(e); } finally { setBusy(null); }
  }
  const s = result?.synthesis;
  return <div className="workspace">
    <aside className="sidebar">
      <a className="brand" href="#main">Consult<span>AI</span><span className="brand-mark">C</span></a>
      <p className="sidebar-caption">USE-CASE ADVISORY</p>
      <div className="nav-current">Assessment workspace</div>
      <div className="sidebar-note"><div className="small-label">THE WORKFLOW</div><p>Frame the business need.<br />Assess the approach.<br />Confirm what matters.</p><hr /><p>React + Bootstrap<br />FastAPI<br />IBM watsonx Orchestrate<br />Granite via watsonx.ai</p></div>
      <div className="sidebar-footer">Independent portfolio prototype.<br />No IBM endorsement implied.</div>
    </aside>
    <main id="main">
      <header className="topbar"><span>Consulting workbench</span><Badge bg="light" text="dark">Portfolio prototype</Badge></header>
      <div className="page-content">
        <div className="page-heading"><div className="eyebrow">FROM BUSINESS PROBLEM TO PROPOSED SOLUTION</div><h1>Start with the right question.</h1><p>Explore whether AI adds value, what a solution needs, and what still requires confirmation.</p></div>
        <div className="workspace-grid">
          <section aria-labelledby="intake-title"><Card className="intake-card"><Card.Body>
            <div className="section-heading"><div><h2 id="intake-title">Business intake</h2><p>Use synthetic or non-sensitive information.</p></div></div>
            <Button variant="outline-primary" className="mb-4 w-100" onClick={example} disabled={!!busy}>Load synthetic invoice example</Button>
            <Form onSubmit={submit}>
              <Form.Group controlId="industry" className="mb-3"><Form.Label>Industry</Form.Label><Form.Select value={intake.industry} onChange={e => change('industry', e.target.value)} disabled={!!busy}>{industries.map(x => <option key={x}>{x}</option>)}</Form.Select></Form.Group>
              <Form.Group controlId="problem" className="mb-3"><Form.Label>Business problem <span className="required">*</span></Form.Label><Form.Control as="textarea" rows={3} required minLength={10} maxLength={6000} placeholder="What happens today, and where does it cause friction?" value={intake.business_problem} onChange={e => change('business_problem', e.target.value)} disabled={!!busy} /></Form.Group>
              <Form.Group controlId="outcome" className="mb-3"><Form.Label>Desired outcome <span className="required">*</span></Form.Label><Form.Control as="textarea" rows={2} required minLength={3} maxLength={3000} placeholder="What would a better outcome look like?" value={intake.desired_outcome} onChange={e => change('desired_outcome', e.target.value)} disabled={!!busy} /></Form.Group>
              <Form.Group controlId="data" className="mb-3"><Form.Label>Available data <span className="optional">Optional</span></Form.Label><Form.Control as="textarea" rows={3} maxLength={5000} placeholder="Sources, formats, quality, and known gaps" value={intake.available_data || ''} onChange={e => change('available_data', e.target.value)} disabled={!!busy} /></Form.Group>
              <Form.Group controlId="constraints" className="mb-4"><Form.Label>Constraints <span className="optional">Optional</span></Form.Label><Form.Control as="textarea" rows={2} maxLength={3000} placeholder="Policy, budget, timeline, or technology constraints" value={intake.constraints || ''} onChange={e => change('constraints', e.target.value)} disabled={!!busy} /></Form.Group>
              <Button type="submit" className="w-100" disabled={!!busy || !runtime?.generation_enabled || !runtime.configuration_present}>{busy === 'generate' ? <><Spinner size="sm" className="me-2" />Assessing with Orchestrate…</> : 'Generate advisory assessment'}</Button>
              <p className="form-footnote">Generation uses your configured IBM account and may incur charges. Allow up to two minutes. No automatic inference retries.</p>
              {runtime && !runtime.generation_enabled && <Alert variant="secondary" className="small">Generation is disabled on the backend. The recorded result is available below.</Alert>}
            </Form>
            <div className="recorded-action"><Button variant="link" onClick={recorded} disabled={!!busy}>{busy === 'recorded' ? 'Loading recorded result…' : 'Open recorded IBM result'}</Button><p>Historical synthetic example · makes no inference call</p></div>
          </Card.Body></Card></section>
          <section className="results" aria-label="Assessment results" aria-busy={busy === 'generate'} aria-live="polite">
            {error && <Alert variant="danger" role="alert">{error}</Alert>}
            {busy === 'generate' && <Card className="loading-card"><Card.Body><Spinner animation="border" variant="primary" /><h2 className="mt-3">Assessing your use case</h2><p>Waiting for the Orchestrate response and backend validation.</p><p className="text-secondary">This is the overall request state. Individual agent activity is not streamed.</p></Card.Body></Card>}
            {!result && busy !== 'generate' && <div className="empty-state"><div className="empty-icon" aria-hidden="true">◎</div><div className="eyebrow">A CLEARER STARTING POINT</div><h2>Your assessment will appear here.</h2><p>Describe the business need or load the synthetic example.<br />The advisory will surface a recommended approach,<br />requirements, safeguards, and questions for discovery.</p><div className="empty-features"><span>Business objective</span><span>Conditional feasibility</span><span>Candidate KPIs</span><span>Confirmation gaps</span></div><p className="empty-caption">AI is one possible approach. Simpler automation may be the right fit.</p></div>}
            {result && s && <>
              <div className="result-toolbar"><Badge bg={result.mode === 'recorded_result' ? 'secondary' : 'primary'}>{result.mode === 'recorded_result' ? 'Recorded result · 25 Nov 2026' : 'Generated advisory'}</Badge><div><Button size="sm" variant="outline-secondary" onClick={() => download(result, 'md')}>Download Markdown</Button><Button size="sm" variant="outline-secondary" className="ms-2" onClick={() => download(result, 'json')}>JSON</Button></div></div>
              <Alert variant="warning"><strong>Advice for review.</strong> Client facts, proposed requirements, and assumptions require confirmation.{result.mode === 'recorded_result' && ' This historical result does not assess the current form.'}</Alert>
              <Card className="recommendation-card mb-3"><Card.Body><div className="eyebrow">RECOMMENDED APPROACH</div><h2>{words(s.recommendation.approach)}</h2><Badge bg="light" text="dark" className="feasibility">{words(s.recommendation.feasibility)}</Badge><p className="mt-3">{s.recommendation.rationale}</p><h3>Business objective</h3><p>{s.supplied_facts.objectives}</p><p className="section-note">Industry: {s.supplied_facts.industry}</p><h3>Conditions to confirm</h3><Items items={s.recommendation.conditions} /></Card.Body></Card>
              <div className="report-grid"><Card><Card.Body><h3>Proposed requirements</h3><p className="section-note">Unverified proposals</p><Items items={s.proposed_requirements.map(x => x.description)} /></Card.Body></Card><Card><Card.Body><h3>Operational safeguards</h3><p className="section-note">Require design and policy approval</p><Items items={s.operational_safeguards.map(x => `${words(x.kind)}: ${x.proposal}`)} /></Card.Body></Card></div>
              <Card className="my-3"><Card.Body><h3>Candidate KPIs</h3><p className="section-note">Definitions for discussion. Targets and alert thresholds are unset.</p><dl className="kpi-list">{s.kpis.map((k, i) => <div key={i}><dt>{k.name}</dt><dd>{k.definition}</dd></div>)}</dl></Card.Body></Card>
              <Card className="my-3 gap-card"><Card.Body><h3>Information requiring confirmation</h3><Items items={s.missing_information} /><h3>Assumptions to challenge</h3><Items items={s.assumptions} /></Card.Body></Card>
              <Card className="my-3"><Card.Body><h3>Limitations and review notes</h3><Items items={[...s.limitations, ...result.review_notes]} />{s.recommendation.tool_disagreements.length > 0 && <><h3>Architect qualifications of Granite findings</h3><Items items={s.recommendation.tool_disagreements} /></>}</Card.Body></Card>
              <details className="evidence-details"><summary>Inspect intake, validation, and execution provenance</summary><p className="mt-3"><strong>Assessed problem:</strong> {s.supplied_facts.business_problem}</p><p><strong>Available data:</strong> {s.supplied_facts.available_data || 'Not supplied'}</p><p><strong>Constraints:</strong> {s.supplied_facts.constraints || 'Not supplied'}</p><dl><dt>Schema / intake match</dt><dd>{result.validation.schema} / {result.validation.intake_match}</dd><dt>Separate tool evidence</dt><dd>{words(result.validation.independent_tool_evidence)}</dd><dt>Strict source/policy checks</dt><dd>{words(result.validation.strict_source_policy_acceptance)}</dd><dt>Runtime environment</dt><dd>{words(result.runtime.environment)}</dd><dt>Architect</dt><dd>{result.runtime.agent_name}</dd><dt>Run ID</dt><dd>{result.runtime.run_id || 'No new run — historical record'}</dd><dt>Model cited by architect</dt><dd>{s.granite_findings.model_id}</dd><dt>Tool invocation cited</dt><dd>{s.granite_findings.invocation_id}</dd>{result.runtime.elapsed_ms !== null && <><dt>Orchestrate run duration</dt><dd>{(result.runtime.elapsed_ms / 1000).toFixed(1)} seconds, excluding authentication</dd></>}</dl><p>Structural checks do not establish factual accuracy or client readiness. Specialist collaboration remains experimental.</p></details>
            </>}
          </section>
        </div>
      </div>
    </main>
  </div>;
}
