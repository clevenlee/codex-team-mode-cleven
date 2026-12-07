<p align="center">
  <img src="./assets/readme/agent-map.webp" width="100%" alt="The main agent coordinates exploration, implementation, and review.">
</p>

# Team Mode

[简体中文](./README.zh-CN.md)

Team Mode is a Codex skill for delegating work to focused subagents. The main agent breaks down the task, resolves open decisions, and accepts the result. It can handle simple tasks directly.

## Roles

| Role | Default configuration | When to use it |
| --- | --- | --- |
| Explorer | GPT-6 Luna Medium, Fast | Map an unknown entry point or call path in a large codebase, either as the requested result or to scope implementation. Handle a known-file lookup inline. |
| Executor | GPT-6.1 Terra Extra High | Implement a bounded change and self-test it. Run relevant checks, fix failures, and rerun in the same context. |
| Tester | GPT-6 Luna Medium | Independently verify a specific behavior that still needs acceptance testing at handoff, regardless of who implemented it. |
| Reviewer | GPT-6.1 Sol High | Review a specified artifact on request, or examine a stable change with material risk before acceptance. |
| ExpertAdvisor | Selected per task | Plan interdependent changes, verify uncertain conclusions against evidence, or handle difficult modeling, automation, and persistent issues. |

Explorer requests Fast by default. Other roles inherit the parent’s service tier. Where available, GPT-6 Fast consumes 2.5 times the Standard credits. Check the child’s runtime record for the effective tier.

Use [Explore](./skills/team-mode/references/explore.md) for substantial codebase discovery and [Simplify](./skills/team-mode/references/simplify.md) for requested or pre-commit complexity review. The main agent chooses how many independent questions merit delegation and handles the findings.

Executor self-testing and independent Tester acceptance can both use browser end-to-end (E2E) tests, UI automation, frontend integration tests, API tests, and backend integration tests. Choose the checks that exercise the affected behavior.

## Recommended models for daily development

| Role | Starting model and effort | When to raise the effort |
| --- | --- | --- |
| Main agent | `gpt-6.2-sol` · `medium` | Use `high` on the same model when several workstreams change a shared contract and the parent must repeatedly reconcile their decisions through final acceptance. |
| ExpertAdvisor (on demand) | `gpt-6.2-astra` · `high` | Use `xhigh` on the same model when a hard-to-reverse decision hinges on interacting constraints, or when the available evidence still supports competing conclusions after a first analysis. |

Select the main model and effort in the Codex session. A single hard question, such as which version to deploy first during a rolling upgrade, is a good reason to call the expert while keeping the main agent at `medium`. Pass the expert’s `model` and `reasoning_effort` at dispatch. If a compatibility result is missing, run the relevant test before spending more effort interpreting the results.

## Dispatch

- Handle small lookups and general research in the main thread. Before editing, delegate even a single bounded change when its deliverable, write scope, and acceptance check are clear. Keep trivial edits inline.
- Dispatch a Tester only when the main agent can name the behavior that still needs independent verification. Supply the requirement, public entry point, environment, and existing coverage. The Tester chooses cases and returns expected and observed behavior, evidence, and reproduction steps for failures. The main agent routes defects back to the implementation owner.
- Give a Reviewer the intended behavior and the exact diff or artifact to inspect. It can follow relevant evidence and save findings while leaving the work under review unchanged.
- Start children with `fork_turns="none"` by default. Only an Executor that needs the full conversation may use `fork_turns="all"`. Choose the ExpertAdvisor model per task. Role prompts and skill dispatch instructions use English.
- At the thread limit, collect outstanding results and use a follow-up for related work. Retry a fresh dispatch when a slot becomes available.
- Children work within their assignments. The main agent coordinates ownership and checks the evidence before final acceptance.

## Installation

```bash
npx skills add oil-oil/codex-team-mode
```

Install the profiles separately. Copy `Explorer.toml`, `Executor.toml`, `Tester.toml`, `Reviewer.toml`, and `ExpertAdvisor.toml` from [agents](./agents) into `~/.codex/agents/` for personal use or the project’s `.codex/agents/` directory for one project. Open a new Codex task or restart if the roles do not appear.

The optional [default.toml](./agents/default.toml) sentinel uses GPT-6 Luna Low and overrides Codex’s built-in default agent to reject dispatches that omit a role. Install it separately if you want this behavior. A personal sentinel affects other tasks too. Move it to `~/.codex/agents-disabled/` to disable it. See the [profile setup guide](./skills/team-mode/references/custom-agents.md).

```text
Use $team-mode for this task. Delegate only where it helps and keep final acceptance in the main thread.
```

## Diagnostics

Read the main agent’s actual model from local task logs or summarize usage across retained sessions. Logs may be incomplete. Cost estimates use dated Standard rates.

```bash
python3 skills/team-mode/scripts/current_model.py
python3 skills/team-mode/scripts/usage_by_model.py --days 7 --by-agent --json
python3 -m unittest discover -s tests
```

A custom profile’s fixed model and reasoning effort take precedence over dispatch-time values. ExpertAdvisor leaves both open for selection per task. See the [Codex subagent documentation](https://learn.chatgpt.com/docs/agent-configuration/subagents#custom-agents).

<p align="center">
  <a href="https://github.com/oil-oil/beautify-github-readme"><img src="./assets/readme/made-with-beautify.svg" width="300" alt="README made with beautify-github-readme"></a>
</p>
