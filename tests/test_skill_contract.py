from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).parents[1]
SKILL = ROOT / "skills" / "team-mode"


class TeamModeResourceTests(unittest.TestCase):
    def test_dispatch_decisions_cover_each_handoff(self) -> None:
        skill = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        routes = dict(re.findall(r"^- `(\w+)` — (.+)$", skill, re.MULTILINE))
        required = {
            "Explorer": ('agent_type="Explorer"', "standalone discovery", "before assigning implementation", "call path", "known-file lookup"),
            "Reviewer": ('agent_type="Reviewer"', "requests a review", "before accepting", "exact diff", "Tester"),
            "Executor": ("before editing", "by default", "single assignment", "trivial edit", "self-testing"),
            "Tester": ("before accepting", "main agent", "existing implementation", "independent acceptance gap"),
            "ExpertAdvisor": ("before committing to a plan", "implementation order", "competing conclusions"),
        }
        for role, triggers in required.items():
            for trigger in triggers:
                with self.subTest(role=role, trigger=trigger):
                    self.assertIn(trigger, routes[role])

    def test_thread_limit_recovery_and_dispatch_contract(self) -> None:
        skill = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        dispatch = skill.split("## Dispatch and thread limits\n", 1)[1].split("\n## ", 1)[0]
        for tool_or_argument in ("spawn_agent", "task_name", "agent_type", "message", "followup_task", "target"):
            with self.subTest(tool_or_argument=tool_or_argument):
                self.assertIn(f"`{tool_or_argument}`", dispatch)
        for rule in ("returns a child identifier", "agent thread limit reached", "pending",
                     "free slot", "only when capacity changes", "independent check still outstanding"):
            with self.subTest(rule=rule):
                self.assertIn(rule, dispatch)

    def test_final_review_covers_the_final_diff(self) -> None:
        simplify = (SKILL / "references/simplify.md").read_text(encoding="utf-8")
        for condition in ("final scoped diff", "added, deleted, or renamed files", "entire diff is unchanged",
                          "brief covered correctness and omissions", "fresh `Reviewer`"):
            with self.subTest(condition=condition):
                self.assertIn(condition, simplify)

    def test_fork_uses_supported_values(self) -> None:
        skill = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        self.assertEqual(set(re.findall(r'fork_turns=([^\s`]+)', skill)), {'"none"', '"all"'})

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
