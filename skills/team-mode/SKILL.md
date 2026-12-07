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

- `Explorer` — dispatch `agent_type="Explorer"` for a standalone discovery request or before assigning implementation when an unknown entry point, owner module, or call path requires substantial investigation in a large codebase. Give it one bounded location question and use its evidence to scope the next step. Handle a known-file lookup inline. See [Explore](references/explore.md).
- `Executor` — before editing, dispatch bounded implementation by default when the deliverable, write scope, and acceptance check are clear. A single assignment qualifies. Handle a trivial edit inline when the handoff costs more than the work. The Executor owns self-testing and reports outcomes and gaps.
- `Tester` — before accepting work from an Executor, the main agent, or an existing implementation, compare observable requirements with the evidence. Dispatch only for a concrete independent acceptance gap, such as access from a session opened before permission was revoked. Supply the requirement, public entry point, environment, and existing coverage. Let the Tester design cases and report expected and observed behavior with evidence. Return defects to the implementation owner for repair.
- `Reviewer` — dispatch `agent_type="Reviewer"` when the user requests a review of an existing artifact, or before accepting a stable change with a material risk of defects or omissions. Give it the intended behavior and the exact diff or artifact. Use its findings to decide repairs. If the open question requires observing runtime behavior, use the Tester route.
- `ExpertAdvisor` — before committing to a plan, dispatch the expert if an unresolved choice changes the implementation order or design. During verification, dispatch when available evidence supports competing conclusions. Obtain missing observations first. Also use the expert for difficult modeling, automation, or a persistent failure. See [Expert help](#expert-help).

For Executor and Tester, choose checks by the behavior under test. Use browser end-to-end (E2E) tests for a user journey through the running application, UI automation for interactions and visible results, frontend integration tests for components working with routing or state, API tests for the HTTP contract, and backend integration tests for service interactions with databases or other dependencies. Reuse the project's test setup and report which dependencies were real or simulated when that affects coverage.

When the user asks to simplify code, or before committing a code change, follow [Simplify](references/simplify.md) for scoped cleanup and final review. The main agent decides which findings to apply and accepts the final result.

For each dispatch, name the intended `agent_type`, count, independent scope, expected return, and write ownership. Keep write scopes separate when agents share a workspace.

Other configured roles and models are allowed when appropriate. Model and effort defaults, plus the optional `default.toml` sentinel, are described in [profile setup](references/custom-agents.md); normal dispatch does not require reading it.

## Dispatch and thread limits

Use `spawn_agent` for new work with an explicit `agent_type`, a unique `task_name`, and a `message`. Report a successful dispatch only after the tool returns a child identifier. For a continuation, use `followup_task` with the existing child's `target`. If a task name is taken, check the existing assignment before choosing a new name for distinct work.

On `agent thread limit reached`, keep the assignment pending. Use the host's wait or status tool to collect results while respecting active write scopes. A finished turn can still occupy an open thread. Reuse the appropriate child for a continuation. For a fresh assignment, wait for a free slot, or release a finished child after collecting its result if the host provides that operation. Retry the pending spawn only when capacity changes. If no slot can be freed, handle eligible work inline and identify any independent check still outstanding.

## Context and handoff

Start a new child with `fork_turns="none"` by default. Always use it for `Tester`, `Reviewer`, and `ExpertAdvisor`, whose value depends on an independent view. Use it for `Explorer` too: a question and codebase path are usually enough.

Give an Executor the relevant decisions in its brief. Use `fork_turns="all"` only if the assignment genuinely needs the full conversation.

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
