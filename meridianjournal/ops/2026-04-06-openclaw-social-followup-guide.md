# OpenClaw + Social Accounts Follow-up Guide (Operator Runbook)

**Owner:** You  
**Support:** Codex (implementation/audit), ClaudeCode (decision support)

## A. OpenClaw Setup Checklist

## A1. Baseline readiness

1. Domain/network decision:
   - private-first deploy
   - no public unauthenticated gateway
2. secrets ready:
   - `OPENCLAW_GATEWAY_TOKEN`
   - model key(s)
   - `DISCORD_BOT_TOKEN`

Exit check:

1. `openclaw` service starts.
2. token auth required for gateway calls.

## A2. Discord channel connection

1. Enable Discord Message Content Intent in bot settings.
2. Invite bot to target server/channels.
3. Add channel via OpenClaw CLI.
4. Run command echo test in `#mj-command`.

Exit check:

1. Bot responds to command.
2. Group channel mention gating works as expected.

## A3. Security hardening

1. Store secrets only in environment/vault.
2. Rotate token if copied to any unsafe channel/document.
3. Run OpenClaw security audit.

Exit check:

1. No secret values appear in repo files.
2. Audit returns no critical findings.

## B. Social Account Setup Checklist

## B1. Instagram + Threads

1. Convert Instagram account to Business/Professional.
2. Connect IG to Facebook Page.
3. Confirm Threads account linked and usable.
4. Validate posting permissions from mobile app.

Exit check:

1. IG post published manually.
2. Threads post published manually.

## B2. Pinterest

1. Confirm business account and board readiness.
2. Validate outbound link behavior (UTM preserved).
3. Publish one test pin with image + link.

Exit check:

1. Pin visible publicly.
2. Link click opens correct destination with UTM intact.

## C. Daily Execution Loop (while setup continues)

1. Publish from latest content pack.
2. Capture URLs immediately after publishing.
3. Fill replay CSV at T+2h and T+24h.
4. Export blocker notes for Codex + ClaudeCode.

## D. Blocker Escalation Template

Use this exact message format in Discord:

```text
[BLOCKER]
time:
stream: openclaw|instagram|threads|pinterest|replay
symptom:
what I already tried:
what I need from Codex:
what I need from ClaudeCode:
```

## E. Failure Rescue Map

| Codepath | Failure | Rescue | Owner |
|---|---|---|---|
| OpenClaw connect | auth fail | rotate token + restart + retest | You |
| Discord routing | no response | check intents + channel mapping | You |
| IG publish | permission denied | verify business/page binding | You |
| Pinterest publish | link stripped | republish with explicit URL field | You |
| Replay capture | missing URL row | backfill from platform history | You |

## F. End-of-day handoff payload

Every day share:

1. `what shipped`
2. `what failed`
3. `what was deferred`
4. `top 3 decisions for tomorrow`

