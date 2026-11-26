"""Intermediate architect contract; not the final multi-agent consulting report."""

from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

Text = Annotated[str, StringConstraints(min_length=1, max_length=1200, pattern=r"\S")]
ModelId = Annotated[str, StringConstraints(pattern=r"^ibm/granite-[a-zA-Z0-9._/-]+$")]
InvocationId = Annotated[str, StringConstraints(
    pattern=r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$",
)]
Approach = Literal[
    "deterministic_automation", "traditional_ml", "generative_ai", "rag",
    "agentic_ai", "hybrid", "insufficient_information",
]
InputField = Literal["industry", "business_problem", "objectives", "available_data", "constraints"]
ToolField = Literal[
    "rationale", "data_requirements", "architecture_components", "technical_kpis",
    "implementation_steps", "risks", "assumptions", "missing_information", "limitations",
]
# v2 references may select all actual assessment fields, including its scalar
# conclusions. The legacy v1 quotation vocabulary remains unchanged.
ReferenceField = Literal[ToolField, "recommended_approach", "feasibility"]
SafeguardKind = Literal[
    "payment_reconciliation", "duplicate_prevention", "bounded_retries", "failure_handling",
]


class ContractModel(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")


class CaseInput(ContractModel):
    industry: str = Field(min_length=1, max_length=200, pattern=r"\S")
    business_problem: str = Field(min_length=10, max_length=6000, pattern=r"\S")
    objectives: str = Field(min_length=3, max_length=3000, pattern=r"\S")
    available_data: str = Field(max_length=5000)
    constraints: str = Field(max_length=3000)


class SuppliedFacts(CaseInput):
    verification: Literal["user_supplied_unverified"]


class ToolQuote(ContractModel):
    field: ToolField
    # Copy a complete string or list item exactly; no paraphrasing under this source label.
    quote: Text


class GraniteSource(ContractModel):
    source: Literal["watsonx.ai"]
    model_id: ModelId
    invocation_id: InvocationId
    recommended_approach: Approach
    feasibility: Literal["feasible", "conditionally_feasible", "not_feasible", "insufficient_information"]


class GraniteFindings(GraniteSource):
    quotes: list[ToolQuote] = Field(min_length=1, max_length=12)


class ToolReference(ContractModel):
    field: ReferenceField
    # Null selects a scalar string; a zero-based integer selects a list item.
    index: int | None = Field(ge=0)


class GraniteReferencedFindings(GraniteSource):
    references: list[ToolReference] = Field(min_length=1, max_length=3)


class ResolvedReference(ToolReference):
    """Derived from retained evidence by Python; never presented as model output."""

    quote: Text


class Recommendation(ContractModel):
    approach: Approach
    # No client-system verification is implemented in this milestone.
    feasibility: Literal["conditionally_feasible", "not_feasible", "insufficient_information"]
    rationale: Text
    conditions: list[Text] = Field(min_length=1, max_length=12)
    tool_disagreements: list[Text] = Field(max_length=12)
    delivery_estimate: None
    pilot_size: None
    execution_schedule: None


class ProposedRequirement(ContractModel):
    description: Text
    verification: Literal["proposed_unverified"]


class Safeguard(ContractModel):
    kind: SafeguardKind
    proposal: Text
    verification: Literal["proposed_unverified"]


class Kpi(ContractModel):
    name: Text
    definition: Text
    target: None
    alert_threshold: None


class ArchitectSynthesis(ContractModel):
    schema_version: Literal["architect_synthesis.v1"]
    supplied_facts: SuppliedFacts
    granite_findings: GraniteFindings
    recommendation: Recommendation
    proposed_requirements: list[ProposedRequirement] = Field(min_length=1, max_length=12)
    assumptions: list[Text] = Field(max_length=12)
    missing_information: list[Text] = Field(min_length=1, max_length=12)
    operational_safeguards: list[Safeguard] = Field(max_length=4)
    kpis: list[Kpi] = Field(min_length=1, max_length=8)
    limitations: list[Text] = Field(min_length=1, max_length=12)

    @model_validator(mode="after")
    def unique_safeguards(self) -> Self:
        kinds = [item.kind for item in self.operational_safeguards]
        if len(kinds) != len(set(kinds)):
            raise ValueError("Duplicate safeguard kinds are not accepted")
        return self


class ArchitectSynthesisV2(ArchitectSynthesis):
    schema_version: Literal["architect_synthesis.v2"]
    granite_findings: GraniteReferencedFindings


class SuccessfulToolEvidence(ContractModel):
    """Minimal envelope for source comparison, not a second hosted-tool schema."""

    status: Literal["success"]
    source: Literal["watsonx.ai"]
    model_id: ModelId
    invocation_id: InvocationId
    latency_ms: int = Field(ge=0)
    # Semantic validity of these fields is not implied by loading the envelope.
    assessment: dict[str, str | list[str]]


class SynthesisEvidence(ContractModel):
    input: CaseInput
    output: SuccessfulToolEvidence
