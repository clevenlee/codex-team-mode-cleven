from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).parents[1]
SKILL = ROOT / "skills" / "team-mode"


class TeamModeResourceTests(unittest.TestCase):
    def test_acceptance_dispatch_contract(self) -> None:
        skill = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        routes = dict(re.findall(r"^- `(\w+)` — (.+)$", skill, re.MULTILINE))
        self.assertIn("self-testing by default", routes["Executor"])
        self.assertIn("dispatch only when", routes["Tester"])
        self.assertIn("independent acceptance testing", routes["Tester"])

    def test_expert_dispatch_defaults(self) -> None:
        skill = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        expert_help = skill.split("## Expert help\n", 1)[1].split("\n## ", 1)[0]
        defaults = next(line for line in expert_help.splitlines() if '`agent_type="ExpertAdvisor"`' in line)
        for argument in ('fork_turns="none"', 'model="gpt-6.2-astra"', 'reasoning_effort="high"'):
            with self.subTest(argument=argument):
                self.assertIn(f"`{argument}`", defaults)

        escalation = next((line for line in expert_help.splitlines() if '`reasoning_effort="xhigh"`' in line), "")
        for condition in ("only when", "hard-to-reverse decision", "interacting constraints",
                          "competing conclusions after a first analysis"):
            with self.subTest(condition=condition):
                self.assertIn(condition, escalation)

    def test_testing_scope_reaches_dispatcher_and_both_roles(self) -> None:
        paths = [SKILL / "SKILL.md", ROOT / "agents/Executor.toml", ROOT / "agents/Tester.toml"]
        methods = ("browser end-to-end (E2E)", "UI automation", "frontend integration",
                   "API tests", "backend integration")
        for path in paths:
            instructions = path.read_text(encoding="utf-8")
            for method in methods:
                with self.subTest(path=path, method=method):
                    self.assertIn(method, instructions)

    def test_tester_profile_is_discoverable_in_both_install_guides(self) -> None:
        for filename in ("README.md", "README.zh-CN.md"):
            with self.subTest(filename=filename):
                guide = (ROOT / filename).read_text(encoding="utf-8")
                self.assertIn("| Tester |", guide)
                self.assertIn("`Tester.toml`", guide)

    def test_skill_local_resources_exist(self) -> None:
        skill = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        references = set(re.findall(r"\]\((references/[^)#]+)\)", skill))
        scripts = set(re.findall(r"scripts/[a-z_]+\.py", skill))
        self.assertTrue(references)
        for target in references | scripts:
            with self.subTest(target=target):
                self.assertTrue((SKILL / target).is_file())


if __name__ == "__main__":
    unittest.main()
