---
name: team-mode
description: "Use when a task may benefit from a bounded subagent for implementation, large-codebase discovery at task start, independent acceptance testing, independent review, requested or pre-commit code simplification, or expert reasoning for planning, verification, modeling, automation, and persistent failures. The main agent chooses whether to delegate and accepts the result. Do not use for simple questions or short work with no meaningful review or delegation."
metadata:
  compatibility: "Codex with custom subagents; local model and usage diagnostics require Python 3.10+ and retained session logs."
---

# Team Mode

The main agent decomposes the user's task, decides what to delegate, and accepts the result. A task's size alone does not require subagents. On activation, send one brief commentary update in the user's language prefixed with `👾` (in Chinese: `👾 已开启小队模式。`).

## When to dispatch

Delegate a defined part of the task when a child can make useful progress through implementation, codebase discovery, review, or expert work. The main agent owns how the parts fit together, unresolved product decisions, and final acceptance. There is no target number of agents or required sequence.

Choose the smallest count that covers the independent work. One child is the default for one bounded question or review lens. Add children only when each can work and report independently, with a distinct question, scope, or lens. A large diff alone is not a reason to fan out.

Consider coordination and usage overhead. Respect the host's active-agent limit; if parallel dispatch is unavailable, continue sequentially or inline without silently dropping coverage.

- `Explorer` — use for substantial codebase discovery at the start of a task. Handle small lookups and general research directly. Read [Explore](references/explore.md) for this route.
- `Executor` — use when the intended result and file ownership are clear enough for independent implementation. Give each target one owner. The Executor owns self-testing by default and reports checks, outcomes, and gaps.
- `Tester` — dispatch only when you can name a behavior that still needs independent acceptance testing after Executor self-testing, such as a permission change across sessions. Supply the requirement, public entry point, environment, and existing coverage. Let the Tester design cases and report expected and observed behavior with evidence. Route defects back to the original Executor for repair.
- `Reviewer` — use when the user asks for review or a completed result has a meaningful risk of unnoticed defects. Review the assigned result without steering toward a suspected answer; save a Markdown report when a lasting record helps.
- `ExpertAdvisor` — use when a plan depends on unresolved architectural choices, a conclusion depends on conflicting or incomplete evidence, or difficult modeling, automation, or repeated failures call for expert reasoning. Delegate the specific decision as soon as it matters. See [Expert help](#expert-help).

For Executor and Tester, choose checks by the behavior under test. Use browser end-to-end (E2E) tests for a user journey through the running application, UI automation for interactions and visible results, frontend integration tests for components working with routing or state, API tests for the HTTP contract, and backend integration tests for service interactions with databases or other dependencies. Reuse the project's test setup and report which dependencies were real or simulated when that affects coverage.

When the user asks to simplify code, or before committing a code change, follow [Simplify](references/simplify.md) for scoped cleanup and final review. The main agent decides which findings to apply and accepts the final result.

For each dispatch, name the intended `agent_type`, count, independent scope, expected return, and write ownership. Keep write scopes separate when agents share a workspace.

Other configured roles and models are allowed when appropriate. Model and effort defaults, plus the optional `default.toml` sentinel, are described in [profile setup](references/custom-agents.md); normal dispatch does not require reading it.

## Context and handoff

Start a new child with `fork_turns="none"` by default. Always use it for `Tester`, `Reviewer`, and `ExpertAdvisor`, whose value depends on an independent view. Use it for `Explorer` too: a question and codebase path are usually enough.

An `Executor` may inherit a small number of recent parent turns when the assignment depends on decisions in that conversation that a short brief would likely omit. Use the smallest useful positive `fork_turns` value; inherit the full conversation only when the whole history is genuinely needed. Reuse an existing child for a direct continuation of its own assignment.

Give the child its assigned question or deliverable, relevant context, and scope. Include the broader user goal when it helps explain the assignment. Pass files, symptoms, and prior attempts as leads, not a fixed diagnosis or checklist. The child chooses its method within the assigned part; the main agent handles changes to the task breakdown and checks the returned work.

## Expert help

A lightweight main model can own requirements, routing, and final acceptance. For a difficult decision, give the expert the goal, constraints, relevant artifacts, and one question. The main agent can dispatch as soon as it can state that question, before drafting a full solution itself.

- **Planning:** When the order of changes depends on compatibility, dependencies, or a costly trade-off, ask for a recommended sequence, its assumptions, and a check that would make the team revise it. Use the accepted plan to assign work.
- **Verification:** When the team has observations but the conclusion is uncertain, give the expert the claim and underlying evidence. Ask which cases the evidence covers, what could invalidate the claim, and which check would resolve any material gap. For independent verification of an expert's own plan, start a fresh child. The main agent inspects the decisive evidence before accepting the conclusion.

By default, explicitly pass `agent_type="ExpertAdvisor"`, `fork_turns="none"`, `model="gpt-6.2-astra"`, and `reasoning_effort="high"` when spawning the expert.

Use `reasoning_effort="xhigh"` on the same model only when a hard-to-reverse decision hinges on interacting constraints, or when the available evidence still supports competing conclusions after a first analysis. If a relevant observation is missing, obtain it first. If the requested model or effort is unavailable, select a supported alternative within these effort limits and report the substitution.

A model fixed in a custom profile takes precedence over a spawn-time choice. See [profile setup](references/custom-agents.md) for model changes; do not assume an explicit model overrides `Explorer`, `Executor`, `Tester`, or `Reviewer`.

## Diagnostics

For a requested usage report, run `python3 scripts/usage_by_model.py`; read [evaluation guidance](references/evaluation.md) when evaluating Team Mode itself. For an interactive-state task that code inspection cannot establish, read [interactive testing guidance](references/interactive-testing.md).
