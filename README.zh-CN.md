<p align="center">
  <img src="./assets/readme/agent-map.webp" width="100%" alt="Team Mode：主 Agent 协调探索、执行与复审三条常规路径。">
</p>

# Team Mode 小队模式

[English](./README.md)

Team Mode 是 Codex Skill。主 Agent 负责拆解、未决判断和最终验收；子 Agent 只接手职责明确、确实值得委派的部分。简单任务可以不派任何子 Agent。

## 角色

| 角色 | 默认配置 | 何时使用 |
| --- | --- | --- |
| Explorer | GPT-6 Luna Medium、Fast | 需要在大型代码库追踪未知入口或调用链时，派发大写的 `Explorer`；可以单独委派定位任务，也可用于确定后续实现范围。已知文件的小查询由主 Agent 处理。 |
| Executor | GPT-6.1 Terra Extra High | 在同一上下文内完成实现、自测、修复和复测。 |
| Tester | GPT-6 Luna Medium | 验收时根据已有证据判断是否需要独立验证，适用于任何实现来源。 |
| Reviewer | GPT-6.1 Sol High | 收到审查请求时检查指定产物，或在验收有实质风险的稳定改动前独立复核。 |
| ExpertAdvisor | 模型按次选择 | 规划有依赖的改动，根据证据验证复杂结论，或处理困难的建模、自动化和反复未解决的问题。 |

Explorer 默认请求 Fast；其他角色沿用主 Agent 的速度档。GPT-6 Fast 可用时，额度消耗为 Standard 的 2.5 倍，实际生效档位以子 Agent 运行记录为准。

Skill 内置 [Explore](./skills/team-mode/references/explore.md) 与 [Simplify](./skills/team-mode/references/simplify.md)：新任务开始时，Explore 按需帮助主 Agent 定位大型代码库；提交代码前，由新的 Reviewer 子 Agent 检查本次改动是否引入不必要的复杂度，主 Agent 处理发现的问题并决定是否提交。

主 Agent 负责拆解用户任务，决定每个子 Agent 的具体问题或交付结果，以及各部分如何衔接。派发时只交代该部分所需的背景、范围和约束；文件位置、故障现象和过往尝试只是线索。子 Agent 在分配的范围内自行选择做法，不重新拆解整个任务。默认以 `fork_turns="none"` 派发；仅当 Executor 确实需要完整对话时才使用 `fork_turns="all"`。ExpertAdvisor 不固定模型，由主 Agent 按次选择。子 Agent 提示词与 Skill 调度指令统一使用英语。

Executor 自测和 Tester 独立验收均可按目标行为选用浏览器端到端测试（E2E）、UI 自动化测试、前端集成测试、API 测试和后端集成测试。

## 日常开发推荐组合

| 角色 | 建议起点 | 何时提高推理档位 |
| --- | --- | --- |
| 主智能体 | `gpt-6.2-sol` · `medium` | 当多个子任务同时修改同一份接口契约，主智能体需要持续协调各方决策直至最终验收时，将同一模型升到 `high`。 |
| ExpertAdvisor（按需派发） | `gpt-6.2-astra` · `high` | 当难以回滚的决定受多项约束相互影响，或首轮分析后已有证据仍支持相互冲突的结论时，将同一模型升到 `xhigh`。 |

在 Codex 主会话中选择主模型和推理档位。遇到单个难题，例如滚动升级时应该先发布哪个版本，可以让主智能体保持 `medium`，将这个问题交给专家。派发时显式传入专家的 `model` 和 `reasoning_effort`。如果缺少某个版本组合的兼容性结果，先补测，再判断是否需要提高推理档位。

## 调度边界

- Explorer 只做大型代码库的文件定位。少量文件查找和普通资料调研由主 Agent 直接处理。
- 动手前先判断能否交给 Executor。交付物、可写范围和验收方式明确时，即使只有一项实现也默认派发。交接成本超过改动本身的小任务由主 Agent 处理。
- Tester 从空历史开始，根据需求、公开入口、环境和已有覆盖自行设计用例，报告预期、实测、证据及失败复现步骤。主 Agent 将缺陷交回实现负责人修复，并负责最终验收。
- 给 Reviewer 明确的 diff 或产物和预期行为，由它报告问题位置、触发条件和影响。需要从真实运行中验证行为时按 Tester 规则派发。
- 达到线程上限时，先收取在途结果，后续相关工作复用原子智能体；新派发等有空位后再试。
- 子 Agent 不继续派发 Agent。主 Agent 检查证据、改动和验收结果后才接受交付。

当前 Codex 有内置的通用 `default` Agent。本仓库另提供**可选**的 [`default.toml`](./agents/default.toml) 哨兵：GPT-6 Luna Low，安装后会覆盖内置 `default`，拒绝漏传角色的派发。Team Mode 不依赖它。个人哨兵会影响其他 Codex 任务，因此默认安装只复制五个工作角色；需要严格拦截时再单独安装。已有哨兵可移到 `~/.codex/agents-disabled/` 可恢复地停用。

## 安装

```bash
npx skills add oil-oil/codex-team-mode
```

Skill 和角色配置分开安装。将 [`agents/`](./agents) 中的 `Explorer.toml`、`Executor.toml`、`Tester.toml`、`Reviewer.toml`、`ExpertAdvisor.toml` 复制到 `~/.codex/agents/`；只给一个项目使用时，复制到该项目的 `.codex/agents/`。角色未立即出现时，新建 Codex 任务或重启。详见[角色配置说明](./skills/team-mode/references/custom-agents.md)。

```text
使用 $team-mode 完成任务。只派发有明确收益的子 Agent，主 Agent 负责最终验收。
```

## 诊断

`current_model.py` 按需从本地任务日志读取主 Agent 实际模型；`usage_by_model.py` 统计本地保留会话的模型和用量。日志可能不完整，费用按注明日期的 Standard 费率估算，不能当作账单。

```bash
python3 skills/team-mode/scripts/current_model.py
python3 skills/team-mode/scripts/usage_by_model.py --days 7 --by-agent --json
python3 -m unittest discover -s tests
```

现行 Codex 的自定义角色 TOML 中固定的模型与思考档会优先于派发时传入的值，因此按次选模使用不固定模型的 ExpertAdvisor；参见[官方子 Agent 文档](https://learn.chatgpt.com/docs/agent-configuration/subagents#custom-agents)。
