import type { ArchitectSynthesisV2 } from './assessment.generated';

export type Advisory = {
  assessment_id: string;
  mode: 'recorded_result' | 'generated_advisory';
  synthesis: Omit<ArchitectSynthesisV2, 'schema_version' | 'granite_findings'> & {
    schema_version: 'architect_synthesis.v1' | 'architect_synthesis.v2';
    granite_findings: { model_id: string; invocation_id: string };
  };
  validation: { schema: string; intake_match: string; independent_tool_evidence: string; strict_source_policy_acceptance: string };
  runtime: { agent_name: string; run_id: string | null; thread_id: string | null; elapsed_ms: number | null; environment: string };
  review_notes: string[];
  tool_execution?: { source: string; model_id: string; invocation_id: string; reported_tool_latency_ms: number } | null;
};
