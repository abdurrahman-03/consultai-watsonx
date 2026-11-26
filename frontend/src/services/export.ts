import type { Advisory } from '../types/advisory';

export function markdown(result: Advisory): string {
  const s = result.synthesis;
  const list = (title: string, items: string[]) => `\n## ${title}\n\n${items.length ? items.map(x => `- ${x}`).join('\n') : 'None supplied; confirm during discovery.'}\n`;
  return `# ConsultAI advisory assessment\n\nMode: ${result.mode}\n\nGenerated advice; requires human review.\n\nIndustry: ${s.supplied_facts.industry}\n\n## Business problem\n\n${s.supplied_facts.business_problem}\n\n## Business objective\n\n${s.supplied_facts.objectives}\n\n## Recommended approach\n\n${s.recommendation.approach.replaceAll('_', ' ')} — ${s.recommendation.feasibility.replaceAll('_', ' ')}\n\n${s.recommendation.rationale}\n`
    + list('Conditions', s.recommendation.conditions)
    + list('Proposed requirements — unverified', s.proposed_requirements.map(x => x.description))
    + list('Proposed safeguards — unverified', s.operational_safeguards.map(x => `${x.kind.replaceAll('_', ' ')}: ${x.proposal}`))
    + list('Candidate KPIs — targets unset', s.kpis.map(x => `${x.name}: ${x.definition}`))
    + list('Information requiring confirmation', s.missing_information)
    + list('Assumptions requiring confirmation', s.assumptions)
    + list('Limitations', s.limitations)
    + list('Review and provenance', result.review_notes)
    + `\n## Validation context\n\nSchema: ${result.validation.schema}\n\nIntake match: ${result.validation.intake_match}\n\nTool evidence: ${result.validation.independent_tool_evidence}\n\nSource/policy checks: ${result.validation.strict_source_policy_acceptance}\n\nEnvironment: ${result.runtime.environment}\n\nRun: ${result.runtime.run_id || 'Historical record; no new run'}\n\nModel cited: ${s.granite_findings.model_id}\n\nInvocation cited: ${s.granite_findings.invocation_id}\n`;
}

export function download(result: Advisory, format: 'json' | 'md') {
  const blob = new Blob([format === 'json' ? JSON.stringify(result, null, 2) : markdown(result)],
    { type: format === 'json' ? 'application/json' : 'text/markdown;charset=utf-8' });
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement('a');
  anchor.href = url; anchor.download = `consultai-${result.mode}-${result.assessment_id}.${format}`;
  anchor.click(); setTimeout(() => URL.revokeObjectURL(url), 1000);
}
