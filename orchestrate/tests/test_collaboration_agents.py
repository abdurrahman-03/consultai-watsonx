"""Local ADK validation only: no hosted models or collaborators are invoked."""

from copy import deepcopy
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
import validate_collaboration_agents as topology


class LocalCollaborationTests(unittest.TestCase):
    def test_four_native_agents_have_valid_local_specs_and_expected_topology(self):
        agents = topology.validate_local_agents()
        self.assertEqual(len(agents), 4)
        self.assertEqual(agents["lead_consultant"].collaborators,
                         ["business_analyst", topology.ARCHITECT, "risk_analyst"])

    def test_wrong_identity_cycles_direct_tool_ownership_and_parallel_mode_are_rejected(self):
        valid = topology.validate_local_agents()
        real_from_spec = topology.Agent.from_spec
        cases = [
            ("lead_consultant", "collaborators", ["business_analyst", "solution_architect", "risk_analyst"]),
            ("business_analyst", "collaborators", ["lead_consultant"]),
            ("lead_consultant", "tools", ["assess_ai_feasibility"]),
            ("risk_analyst", "tools", ["assess_ai_feasibility"]),
            (topology.ARCHITECT, "tools", []),
            (topology.ARCHITECT, "llm", "changed-model"),
            ("lead_consultant", "coordination", "parallel"),
        ]
        for name, field, value in cases:
            with self.subTest(agent=name, field=field):
                mutated = deepcopy(valid)
                setattr(mutated[name], field, value)

                def from_spec(path):
                    filename = Path(path).name
                    for agent_name, expected_filename in topology.FILES.items():
                        if filename == expected_filename:
                            return mutated[agent_name]
                    return real_from_spec(path)

                with patch.object(topology.Agent, "from_spec", side_effect=from_spec):
                    with self.assertRaises(ValueError):
                        topology.validate_local_agents()


if __name__ == "__main__":
    unittest.main()
