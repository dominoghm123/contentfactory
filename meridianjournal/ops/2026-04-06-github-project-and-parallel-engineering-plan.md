# MeridianJournal Engineering Plan (Compressed)

**Date:** 2026-04-06  
**Context:** only 2 execution days left (2026-04-06 to 2026-04-07)

## Step 0 (CEO + Eng Compression)

1. Core outcome is no longer "build full platform", it is "prove closed-loop operations with evidence".
2. Minimum shipping unit:
   - content production
   - content management
   - manual distribution
   - replay capture and next-step decision
3. Scope smell control:
   - no new platform integration unless blocking
   - no auto-publish
   - no full production OpenClaw dependency for this 2-day proof
4. Selected review posture:
   - CEO mode: `SCOPE REDUCTION`
   - Eng mode: `SMALL CHANGE` execution discipline

## Project vs Repository (for your current confusion)

1. **Repository** (`dominoghm123/contentfactory`) is the code and file container.
2. **GitHub Project** (`users/dominoghm123/projects/1`) is a planning/ops board that can track work from one or many repositories.
3. Relationship:
   - one repo can feed multiple projects
   - one project can include issues/PRs from multiple repos
4. For your setup:
   - keep `contentfactory` as the code home now
   - use Project #1 as portfolio-level execution board
   - use project fields to coordinate you + Codex + ClaudeCode

## Recommended GitHub Project Field Schema

Create these fields in Project #1:

1. `Track` (single select): `MeridianJournal`, `Other`
2. `Stream` (single select): `Content`, `Ops`, `Data`, `UI Demo`
3. `Owner` (single select): `You`, `Codex`, `ClaudeCode`
4. `Status` (single select): `Backlog`, `Today`, `Doing`, `Review`, `Blocked`, `Done`
5. `Risk` (single select): `Low`, `Med`, `High`
6. `Due` (date)
7. `Proof` (text): URL/path to output artifact

## Board Views (must-have)

1. `Today` filter:
   - `Track = MeridianJournal` and `Status in (Today, Doing, Blocked)`
2. `Owner lanes` board:
   - grouped by `Owner` for parallelization clarity
3. `Risk first` table:
   - sorted by `Risk desc`, then `Due asc`
4. `Proof required`:
   - show only `Status = Review` where `Proof` empty

## Parallel Collaboration Model (You + Codex + ClaudeCode)

1. **You**: environment setup, account setup, publication execution.
2. **Codex (me)**: development + audit + workflow hardening + demo UI delivery.
3. **ClaudeCode**: decision copilot and strategy debate partner.

Operating rule:

1. Every task card has one owner only.
2. Every handoff must include:
   - current artifact path
   - next action
   - blocker flag
3. No parallel edits in the same file unless explicitly coordinated.

## Git Worktree Strategy (Codex gittree fast parallel dev)

Use separate worktrees per stream, all from the same repo:

```bash
cd /Users/dqc76/Documents/Incubation\ Project\|孵化\&闭环潜力项目/contentfactory

# 1) create branches
git branch codex/mj-ui-demo
git branch codex/mj-replay-hardening
git branch claude/mj-strategy

# 2) create worktrees
git worktree add ../cf-mj-ui-demo codex/mj-ui-demo
git worktree add ../cf-mj-replay codex/mj-replay-hardening
git worktree add ../cf-mj-strategy claude/mj-strategy
```

Conventions:

1. branch prefix:
   - `codex/...` for implementation streams
   - `claude/...` for strategy/doc streams
2. never share one worktree among multiple operators.
3. merge order:
   - replay/data first
   - UI second
   - docs/decision summary last

## 2-Day Task Decomposition (Parallel-safe)

1. `T1` Content pack v3 (copy + images) - Owner: Codex
2. `T2` Manual publish + URL logging - Owner: You
3. `T3` Replay capture T+2/T+24 - Owner: You
4. `T4` Replay QA + decision memo - Owner: Codex
5. `T5` OpenClaw deploy progress and token hardening - Owner: You
6. `T6` Demo UI assembly and data wiring - Owner: Codex
7. `T7` Go/No-Go decision on next-cycle automation - Owner: You + ClaudeCode

## NOT in scope (this 2-day cycle)

1. Full CI/CD and production-grade infra pipelines.
2. Full auto-publishing.
3. Multi-project repo split refactor.
4. New toolchain introduction beyond current stack.

## What already exists (reuse, don't rebuild)

1. Existing 2-day execution plan and day2 content packs.
2. Existing replay CSV and decision memo template.
3. Existing image generation script for IG/Pinterest assets.
4. Existing OpenClaw security decision notes.

