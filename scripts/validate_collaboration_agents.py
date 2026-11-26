"""Validate the local native-agent topology with the installed ADK, entirely offline.

Run with orchestrate/.venv/bin/python after sourcing scripts/activate.sh.
"""

from pathlib import Path

from ibm_watsonx_orchestrate.agent_builder.agents.agent import Agent

ROOT = Path(__file__).resolve().parents[1]
ARCHITECT = "Untitled_Agent_1_8781x2"
FILES = {
    "lead_consultant": "lead_consultant.yaml",
    "business_analyst": "business_analyst.yaml",
    ARCHITECT: "solution_architect.yaml",
    "risk_analyst": "risk_analyst.yaml",
}


def validate_local_agents() -> dict[str, Agent]:
    agents = {
        name: Agent.from_spec(str(ROOT / "orchestrate/agents" / filename))
        for name, filename in FILES.items()
    }
    for name, agent in agents.items():
        if agent.name != name or agent.kind != "native":
            raise ValueError("Unexpected native agent identity")
    lead = agents["lead_consultant"]
    expected = ["business_analyst", ARCHITECT, "risk_analyst"]
    if lead.collaborators != expected or lead.tools:
        raise ValueError("Lead must use the three native collaborators and no direct tools")
    if lead.coordination is not None:
        raise ValueError("Parallel coordination is not configured for dependent reviews")
    for name in expected:
        if agents[name].collaborators:
            raise ValueError("Specialist back-edges or nested collaborators are unexpected")
    for name in ("business_analyst", "risk_analyst"):
        if agents[name].tools:
            raise ValueError("Business and risk agents must not have direct tools")
    if agents[ARCHITECT].tools != ["assess_ai_feasibility"]:
        raise ValueError("Existing architect must retain its feasibility tool")
    baseline = Agent.from_spec(str(ROOT / "orchestrate/agents/baselines/solution_architect.pre_tool.yaml"))
    for field in ("name", "llm", "style"):
        if getattr(agents[ARCHITECT], field) != getattr(baseline, field):
            raise ValueError("Architect identity, model or style changed from the baseline")
    return agents


if __name__ == "__main__":
    validate_local_agents()
    print("PASS: installed ADK accepts four local native specs; topology/tool ownership checked offline")
