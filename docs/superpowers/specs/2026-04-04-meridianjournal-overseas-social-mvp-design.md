# Meridian Journal 海外社媒内容工厂 MVP 设计稿

**日期：** 2026-04-04  
**负责人：** Meridian Journal（Domino）  
**规划窗口：** 2026-04-04 至 2026-04-08（共 5 天）  
**主渠道：** Instagram、Pinterest、Threads、Discord  
**技术方案：** OpenClaw + n8n + Claude

## 1. 目标

为 Meridian Journal 搭建一套严格受控的 MVP 内容工厂，使其能够：

1. 每天产出由洞察驱动的内容判断。
2. 为 IG、Pinterest、Threads 生成并管理可直接发布的素材包。
3. 跑通增长回测闭环，形成次日优化建议。
4. 在 MVP 阶段坚持人工发布，不做自动发布。
5. 通过结构化 handoff 文件，让 Codex 与 Claude 的协作上下文始终同步。

## 2. 已锁定决策（来自前期 brainstorming）

1. 策略优先级：`insights first`，但仍要端到端执行。
2. 范围模式：只做 `MVP`，防止能力外溢。
3. 增长方式：`Organic only`，本轮不投广告。
4. 平台范围：`Instagram + Pinterest + Threads`。
5. 目标区域：`北美优先`。
6. KPI 方式：`内容资产 KPI 优先`，但必须具备完整增长回测能力。
7. 执行形态：`双轨并行`：
   - A 线：每日内容包与人工发布
   - B 线：平台接入与回测自动化并行推进
8. MVP 发布策略：`只做人工发布`。
9. 系统架构：`OpenClaw（命令与 agent 层） + n8n（编排层） + Claude（分析与生成层）`。
10. 现有 Discord 分析 skill 必须复用，并并入统一流程。

## 3. MVP 范围与非范围

### 3.1 范围内

1. 每日洞察整理与选题建议。
2. 每日内容包生成：
   - IG 图文 / carousel 文案包
   - 从 IG 核心角度拆出的 Pinterest 变体
   - 每天 1 条由 IG 叙事改写出的 Threads 短帖
   - 如有余力，可补可选的 IG Story 支撑卡片与文案
3. 内容管理状态机与状态追踪。
4. 每日人工发布工作流与 checklist。
5. 自动回测采集：
   - 在权限可用范围内采集 IG / Pinterest 指标
   - UTM 级流量信号
   - MailerLite 与 Payhip 的下游转化信号
6. 每日把 replay 报告推送到 Discord。
7. 为 Codex 与 Claude 协作生成每日 handoff 文件。

### 3.2 明确不做（MVP 护栏）

1. IG / Pinterest / Threads 的全自动发布。
2. 大型 BI 看板产品化。
3. 完整竞品抓取平台。
4. 在这 5 天内接 Coze 或 Dify。
5. 复杂角色权限系统。
6. 北美之外的多区域增长策略优化。

## 4. 5 天冲刺的目标产出

1. IG：6 条高质量内容，不追求高频。
2. Pinterest：16 至 24 条 pins。
3. Threads：每天 1 条轻量短帖。
4. IG Stories：只做可选支撑，不作为核心 KPI。
5. 每日 replay 报告，且要能给出可执行优化建议。
6. 一份周度综合结论：`keep / stop / test next`，作为后续周更模板。

## 5. MVP 系统架构

```text
Discord（#mj-command / #mj-insights / #mj-content / #mj-replay）
    ->
OpenClaw 命令路由与 agent 提示
    ->
Claude 推理层（洞察提炼 / 选题分析 / 内容草稿 / 回测解释）
    ->
n8n 确定性工作流（定时 / webhook / ETL / 重试 / 告警）
    ->
Content Manager（内容状态单一真相源）
    ->
人工发布到 IG / Pinterest / Threads
    ->
Metrics Collector（平台数据 + UTM + MailerLite + Payhip）
    ->
Replay Analyzer 输出到 Discord + Daily Decision Context
```

### 5.1 职责分工

1. OpenClaw：接收命令、判断意图、分发 AI 任务、把结果格式化回 Discord。
2. Claude：保证分析与生成质量。
3. n8n：定时 / webhook / 数据拉取 / 重试 / 告警 / 结构化落库。
4. Content Manager：维护内容状态生命周期与元数据一致性。
5. 人（Domino）：最终审核与人工发布。

## 6. 内容工厂节点（端到端）

1. `Insight Node`
   - 输入：品牌背景、既有表现、账号 / 选题分析结果、平台趋势
   - 输出：每日洞察摘要与排序后的候选选题
2. `Generation Node`
   - 输入：已批准的 topic brief
   - 输出：IG 主内容包 + Pinterest 变体 + Threads 改写稿
3. `Management Node`
   - 维护状态、版本、元数据标签、发布 checklist
4. `Distribution Node`
   - 执行人工发布，记录时间戳与链接
5. `Replay Node`
   - 拉取指标与转化信号
   - 输出记分卡与次日建议

## 7. 内容状态机

```text
IDEA_CAPTURED
-> BRIEF_READY
-> DRAFT_READY
-> QA_PASSED
-> APPROVED
-> SCHEDULED
-> PUBLISHED
-> REPLAY_READY
-> REPLAY_ANALYZED
-> ITERATED | ARCHIVED
```

### 7.1 硬闸门

1. 没有 `BRIEF_READY` 不允许开始生成。
2. 没有 `QA_PASSED` 与 `APPROVED` 不允许发布。
3. 没有 `REPLAY_ANALYZED` 不允许复用到下一轮。
4. `SCHEDULED` 在这里表示“已经安排了人工发布时间槽位”，不是自动定时发布。

## 8. Discord 运行模型

### 8.1 频道

1. `#mj-command`：操作命令与审批
2. `#mj-insights`：每日洞察流
3. `#mj-content`：内容包审核与发布 checklist
4. `#mj-replay`：回测数据、发现、次日动作

### 8.2 MVP 命令面

1. `/analyze-topic <topic>`
2. `/analyze-account <handle_or_url>`
3. `/build-today-pack`
4. `/publish-checklist <content_id>`
5. `/replay-daily`
6. `/handoff-context`

现有的手动分析 skill 输出，必须映射到这一套统一命令面和状态流中。

## 9. 数据契约（MVP JSON）

每条事件 payload 建议至少包含：

1. `task_id`
2. `content_id`
3. `platform`
4. `source_channel`
5. `timestamp_utc`
6. `run_date`
7. `status`
8. `version`

核心事件类型：

1. `analysis.request`
2. `analysis.result`
3. `content.pack.request`
4. `content.pack.result`
5. `publish.event`
6. `replay.snapshot`
7. `replay.decision`
8. `context.handoff`

## 10. 5 天执行计划

### Day 1（2026-04-04）

1. 搭起 Discord 频道结构与命令路由。
2. 把现有手动分析 skill 接入统一流程。
3. 初始化内容状态机字段。
4. 交付第一批人工发布内容包。

### Day 2（2026-04-05）

1. 开始接可用的平台与转化数据入口。
2. 输出第一版自动 replay 报告。
3. 持续每日内容包与人工发布。

### Day 3（2026-04-06）

1. 稳定双轨并行操作。
2. 跑出第一次“什么有效 / 什么低效”的明确判断。
3. 如果内容质量允许，执行一次 IG 双更。

### Day 4（2026-04-07）

1. 用 replay 结果调整钩子、CTA 与内容包装。
2. 明确版本迭代（v1 -> v2）。
3. 继续保持每日内容包与 replay 节奏。

### Day 5（2026-04-08）

1. 交付本轮最后一天内容包。
2. 发布周度综合报告：
   - Keep doing
   - Stop doing
   - Next tests
3. 固化 MVP 的 SOP，供下轮延续。

## 11. 验收标准

满足以下条件即视为 MVP 完成：

1. 内容产出达标：
   - IG 6 条，Pinterest 16 至 24 条，Threads 每日内容包
2. 每日 replay 报告能自动发到 Discord
3. 至少发生一次已验证的优化闭环：
   - replay 发现 -> 策略调整 -> 次日执行
4. 现有手动分析 skill 已并入统一命令与状态流
5. 本轮没有实现自动发布能力
6. IG Stories 仅作辅助，不阻塞 MVP 验收

## 12. 风险与应对

1. **IG Business / API 就绪风险**
   - 应对：双轨推进，内容包生产与人工发布不被阻塞。
2. **范围膨胀风险**
   - 应对：用明确非范围清单做闸门，新需求先过 MVP 判断。
3. **平台数据缺失风险**
   - 应对：在 replay 输出中标注可信度，必要时允许人工补录。
4. **工具链复杂度风险**
   - 应对：本轮只保留 OpenClaw + n8n + Claude，不再加额外平台。

## 13. 测试与运行检查

1. 命令测试：
   - 每条命令都返回确定性的结构化结果。
2. 状态迁移测试：
   - 非法状态跳转必须被拒绝并记录。
3. Replay 流水线测试：
   - 缺字段、空指标、API 失败都必须给出可见告警。
4. 每日 dry-run：
   - 至少跑一次从 `analysis.request` 到 `context.handoff` 的完整闭环。
