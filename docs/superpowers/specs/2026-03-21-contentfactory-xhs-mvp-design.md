# ContentFactory XHS MVP Design

Date: 2026-03-21
Owner: dqc76

## Summary
Build a two-stage MVP pipeline for Xiaohongshu (XHS) using existing mcporter + local MCP interface. Stage 1 fetches data and writes raw JSON. Stage 2 renders a daily Markdown analysis file. The MVP targets account case-study analysis for future monetization and learning.

## Goals
- Fetch XHS data for up to 5 accounts per run (manual trigger).
- Accounts are selected automatically from keyword search by total engagement (likes + collects + comments), all history.
- Capture account, collections, note list, and note detail fields (defined below).
- Write raw JSON to `contentfactory/xhs/raw/`.
- Render daily Markdown to `contentfactory/xhs/analysis/xhs_YYYY-MM-DD.md`.
- Markdown structure: account -> collections, each collection shows only the highest-engagement note.

## Non-Goals (MVP)
- Scheduling / automation.
- Multi-platform (only XHS).
- Downstream content production, distribution, or analytics dashboards.
- Paid account access or login flows.

## Directory Layout
- `contentfactory/xhs/raw/` raw JSON files
- `contentfactory/xhs/analysis/` daily Markdown output
- `contentfactory/keywords.md` keyword list (one keyword per line)

## Data Sources / Access
- Use existing `mcporter` CLI and local MCP server:
  - MCP server: `http://localhost:18060/mcp`
  - Calls to XHS endpoints (search, account, collections, notes, note detail)

## Selection Logic
1. Read keywords from `contentfactory/keywords.md`.
2. For each keyword, search feeds and collect candidate accounts.
3. Aggregate candidates across keywords, de-duplicate by `user_id`.
4. Rank by total engagement = likes + collects + comments (all history).
5. Select top 5 accounts.

## Field Requirements
### Account
- `user_id`
- `nickname`
- `bio`
- `follower_count`
- `note_count`
- `verified`
- `tags`

### Collection
- `collection_id`
- `collection_name`
- `note_count`
- `top_note_id`

### Note List
- `note_id`
- `title`
- `note_type` (image/video)
- `publish_time`
- `like_count`
- `collect_count`
- `comment_count`
- `share_count`

### Note Detail
- `content_text`
- `cover_url`
- `media_urls`
- `topics`
- `mentions`
- `location`

## Raw JSON Format (MVP)
Store a single JSON per run under `contentfactory/xhs/raw/`:
- `run_date`
- `keywords`
- `selected_accounts` (list)
- `accounts` (array of account objects + collections + notes + note_detail)
- `errors` (array of error objects)

## Markdown Rendering
Daily file: `contentfactory/xhs/analysis/xhs_YYYY-MM-DD.md`

Structure:
- Header: date, keywords, selection summary (top 5)
- For each account:
  - Account summary (fields above)
  - Collections:
    - Each collection section contains only the single highest-engagement note

Account with no collections:
- Output account summary and show highest-engagement note from all notes as a default collection (no explicit collection name).

## Error Handling
- Keyword with no results: record in raw JSON; mention in Markdown.
- Account with no collections: output account summary and default top note.
- Collection with no notes: keep collection header and mark as empty.
- Missing fields: keep empty value and mark as missing in Markdown.
- Fetch failure: record `errors` with account/note id, error message, timestamp.
- Wind-control / verification: stop run; Markdown top banner notes incomplete run, keep partial data.

## Testing / Validation (Manual)
1. Run with a single keyword; verify raw JSON and Markdown outputs are created.
2. Simulate API failure; confirm `errors` array and Markdown warning.
3. Run on two different dates; confirm outputs do not overwrite.
4. Verify account without collections outputs account summary and default top note.

## Open Questions
- Which exact mcporter endpoints will be used for collections and note details?
- How to compute engagement when a field is missing (default 0)?

