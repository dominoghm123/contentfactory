# Meridian Journal Overseas Social Content Factory MVP Design

**Date:** 2026-04-04  
**Owner:** Meridian Journal (Domino)  
**Planning window:** 2026-04-04 to 2026-04-08 (5 days, inclusive)  
**Primary channels:** Instagram, Pinterest, Threads, Discord  
**Stack decision:** OpenClaw + n8n + Claude  

## 1. Objective

Build a strict MVP social content factory for Meridian Journal that can:

1. Produce insight-driven content decisions daily.
2. Generate and manage publish-ready assets for IG, Pinterest, and Threads.
3. Run a full growth replay loop with automated data collection and next-day recommendations.
4. Keep human-in-the-loop publishing (no auto-publish in MVP).
5. Keep Codex + Claude collaboration context synchronized via structured daily handoff files.

## 2. Locked Decisions (from brainstorming)

1. Strategy priority: `Insights first`, but still end-to-end operational.
2. Scope mode: `MVP only`, no feature spillover.
3. Growth motion: `Organic only` (no paid ads in this sprint).
4. Channel scope: `Instagram + Pinterest + Threads`.
5. Audience geography: `North America first`.
6. KPI mode: `Content asset KPI first`, but must include full growth replay capability.
7. Execution style: `Dual-track`:
   - Track A: daily publishing package + manual posting.
   - Track B: platform integration and replay automation in parallel.
8. Publishing policy in MVP: `Manual publish only`.
9. System architecture: `OpenClaw (command/agent layer) + n8n (workflow orchestration) + Claude (analysis/generation)`.
10. Existing Discord analysis skill must be reused and merged into the unified flow.

## 3. MVP Scope and Non-Scope

### 3.1 In Scope

1. Daily insight digestion and topic recommendations.
2. Daily content package generation:
   - IG carousel/static post copy package.
   - Pinterest pin variants derived from IG core angle.
   - 1 Threads short post per day derived from IG narrative.
   - Optional IG Story support card/copy when available.
3. Content management state machine and status tracking.
4. Daily manual publication workflow with checklist.
5. Automated replay ingestion:
   - IG/Pinterest metrics where access is available.
   - UTM-level traffic signals.
   - MailerLite and Payhip downstream conversion signals.
6. Daily replay report pushed to Discord.
7. Daily context handoff files for Codex + Claude collaboration.

### 3.2 Explicitly Out of Scope (MVP guardrails)

1. Full auto-publishing to IG/Pinterest/Threads.
2. Large BI dashboard productization.
3. Full competitor crawling platform.
4. Coze or Dify integration in this 5-day window.
5. Complex role/permission systems.
6. Multi-region growth strategy optimization beyond North America.

## 4. Target Output (5-day sprint)

1. IG: 6 posts (high quality, not high frequency).
2. Pinterest: 16-24 pins.
3. Threads: 1 short post per day (derived and lightweight).
4. IG Stories: optional support only (not a core KPI).
5. Daily replay report with actionable optimization guidance.
6. One weekly synthesis with "keep / stop / test next" actions, reusable as the recurring weekly template after this sprint.

## 5. System Architecture (MVP)

```text
Discord (#mj-command / #mj-insights / #mj-content / #mj-replay)
    ->
OpenClaw command router + agent prompts
    ->
Claude reasoning (insight extraction / topic analysis / content draft / replay interpretation)
    ->
n8n deterministic workflows (schedule / webhook / ETL / retries / alerts)
    ->
Content Manager (single source of truth for content item states)
    ->
Human manual publish to IG / Pinterest / Threads
    ->
Metrics Collector (platform + UTM + MailerLite + Payhip)
    ->
Replay Analyzer output to Discord + Daily Decision Context
```

### 5.1 Responsibility Split

1. OpenClaw: command intake, intent routing, AI task dispatch, response formatting to Discord.
2. Claude: analysis and generation quality.
3. n8n: schedule/webhook orchestration, data pulls, retries, error alerts, structured persistence.
4. Content Manager: item status lifecycle and metadata consistency.
5. Human (Domino): final publish action and final approval gate.

## 6. Content Factory Nodes (End-to-End)

1. `Insight Node`
   - Inputs: brand context, prior performance, selected account/topic analysis, platform trends.
   - Output: daily insight digest + ranked topic candidates.

2. `Generation Node`
   - Inputs: approved topic brief.
   - Output: IG core post package + Pinterest variants + Threads derivative.

3. `Management Node`
   - Maintains status, versions, metadata tags, publish checklist.

4. `Distribution Node`
   - Manual publish execution with checklist and timestamp logging.

5. `Replay Node`
   - Pulls metrics and conversion signals.
   - Produces scorecard + next-day recommendations.

## 7. Content State Machine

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

### 7.1 Hard Gates

1. No generation without `BRIEF_READY`.
2. No publish action without `QA_PASSED` and `APPROVED`.
3. No next-round reuse without `REPLAY_ANALYZED`.
4. `SCHEDULED` means "queued with a planned manual posting slot" (not automated platform scheduling).

## 8. Discord Operating Model

### 8.1 Channels

1. `#mj-command`: operator commands and approvals.
2. `#mj-insights`: daily insight feed.
3. `#mj-content`: content package review and publish checklist.
4. `#mj-replay`: replay metrics, findings, and next-day actions.

### 8.2 MVP Command Surface (unified)

1. `/analyze-topic <topic>`
2. `/analyze-account <handle_or_url>`
3. `/build-today-pack`
4. `/publish-checklist <content_id>`
5. `/replay-daily`
6. `/handoff-context`

Existing manual analysis skill output must map into this same command surface and status flow.

## 9. Data Contract (MVP JSON)

Each event payload should include:

1. `task_id`
2. `content_id`
3. `platform`
4. `source_channel`
5. `timestamp_utc`
6. `run_date`
7. `status`
8. `version`

Core event types:

1. `analysis.request`
2. `analysis.result`
3. `content.pack.request`
4. `content.pack.result`
5. `publish.event`
6. `replay.snapshot`
7. `replay.decision`
8. `context.handoff`

## 10. 5-Day Execution Plan

### Day 1 (2026-04-04)

1. Set Discord channel structure and command routing.
2. Connect existing manual analysis skill into unified flow.
3. Bootstrap content manager with state machine fields.
4. Deliver first daily package for manual posting.

### Day 2 (2026-04-05)

1. Enable n8n ingestion for available platform and conversion sources.
2. Generate first automated replay report.
3. Continue daily package output and manual publish.

### Day 3 (2026-04-06)

1. Stabilize dual-track operations.
2. Run first clear "what works / what underperforms" decision pass.
3. Execute one IG double-post day if content quality is preserved.

### Day 4 (2026-04-07)

1. Apply replay-driven optimization to hooks, CTA, and packaging.
2. Version content strategy assumptions explicitly (v1 to v2).
3. Maintain daily package and replay cadence.

### Day 5 (2026-04-08)

1. Deliver final sprint-day package.
2. Publish weekly synthesis report:
   - Keep doing
   - Stop doing
   - Next tests
3. Freeze MVP SOP for next cycle continuation.

## 11. Acceptance Criteria

MVP is considered complete when all are true:

1. Content output target is achieved:
   - IG 6 posts, Pinterest 16-24 pins, Threads daily post package.
2. Daily replay reports are automatically delivered to Discord.
3. At least one verified optimization cycle has happened:
   - replay finding -> strategy adjustment -> next-day execution.
4. Existing manual analysis skill is integrated into unified command + state flow.
5. No auto-publish capability is implemented in this sprint.
6. IG Stories are optional support content and do not block MVP acceptance.

## 12. Risks and Mitigations

1. **IG business/API readiness risk**
   - Mitigation: dual-track execution; do not block package production or manual publish.

2. **Scope creep risk**
   - Mitigation: explicit non-scope list; any new request evaluated against MVP gate.

3. **Data gaps across platforms**
   - Mitigation: mark confidence level in replay output; use fallback manual input where needed.

4. **Toolchain complexity risk**
   - Mitigation: keep only OpenClaw + n8n + Claude in this sprint; no extra workflow platforms.

## 13. Testing and Operational Checks (MVP)

1. Command tests:
   - Every command returns a deterministic response format.

2. State transition tests:
   - Invalid state jumps are rejected and logged.

3. Replay pipeline tests:
   - Missing fields, empty metrics, and API failures produce visible alerts.

4. Daily run test:
   - One complete dry-run from `analysis.request` to `context.handoff`.

## 14. Context Collaboration Protocol (Codex + Claude)

Every day produce two files:

1. `Daily-Run-Context-YYYY-MM-DD.md`
   - What ran, what published, what failed, what changed.

2. `Decision-Context-YYYY-MM-DD.md`
   - Core decisions, rationale, open risks, next-day priorities.

These files are the canonical handoff artifacts for cross-agent continuity.

## 15. CEO-Review Lens Applied (for this MVP)

1. Selected mode for this sprint: `Scope Reduction discipline`.
2. Strategic principle: build only the smallest closed loop that can be repeated daily.
3. Immediate 10x ideas are intentionally deferred until replay data proves core loop stability.

## 16. Next Step (after spec approval)

If this spec is approved by user review, the next action is to create an implementation plan via `writing-plans` workflow.
