# Day 1 Execution Plan (2026-04-04)

## Scope (MVP Only)

1. Decide and lock the safest cloud deployment pattern for OpenClaw.
2. Keep manual publishing in place (no auto-publish).
3. Deliver today's publish-ready content package.
4. Start replay-ready tracking structure for tomorrow's iteration.

## Deployment Decision

### Recommended Provider: Fly.io (Private Deployment Mode)

Reason:

1. OpenClaw has first-party Fly deployment docs, including hardened private mode.
2. Fly supports private networking, private addressing, and WireGuard access patterns.
3. Fly supports encrypted secrets and encrypted volumes by default, reducing Day 1 security footguns.

### Why not "simpler public deploy" for MVP

Public default on Fly is convenient, but OpenClaw docs explicitly note this increases discoverability. For this project we prefer private-first to align with the personal-assistant trust model.

### Cloud Supplier Evaluation (Day 1)

| Option | Security posture for this MVP | Time-to-live | Decision |
|---|---|---|---|
| Fly.io private deployment | Strong: private networking + private addressing + encrypted secrets/volumes + first-party OpenClaw private guide | Fast (hours) | **Choose now** |
| GCP (Cloud Run path) | Strong long-term controls, but OpenClaw stack setup for this project is heavier in Day 1 | Medium | Defer |
| Railway quick deploy | Fast, but defaults are more public-facing and need extra hardening work for control-plane isolation | Fast | Do not choose for security-first start |

## OpenClaw-Specific Security Constraints

1. OpenClaw gateway security model is single trusted boundary per gateway (not a multi-tenant shared boundary pattern).
2. Non-loopback binding without auth is blocked by default in CLI setup flow.
3. Channel integrations should be scoped minimally; Discord group channels default to mention-required behavior.

## Security Baseline (Day 1 Non-Negotiables)

1. One trust boundary per gateway (single operator model).
2. Private deployment (no public IP exposure for control surface).
3. `gateway.auth.mode = token` with long random token.
4. Keep secrets in env/vault, not in `openclaw.json`.
5. Run `openclaw security audit` after initial setup.
6. Discord group channels require mention by default.
7. n8n over SSL/reverse proxy; disable public API if unused.

## Day 1 Task Board

### A. Infra + Security

1. Create Fly app and encrypted volume.
2. Configure secrets:
   - `OPENCLAW_GATEWAY_TOKEN`
   - model provider keys
   - `DISCORD_BOT_TOKEN`
3. Deploy OpenClaw gateway.
4. Confirm private connectivity and auth gate.
5. Run `openclaw security audit --deep`.

### B. Discord + Channel Ops

1. Set up Discord bot intents (Message Content required).
2. Add channel account via CLI.
3. Verify response path in `#mj-command` and `#mj-insights`.
4. Set mention gating for guild channels.

### C. n8n Security-First Setup (No Scope Creep)

1. Create minimal n8n instance.
2. Enforce SSL via reverse proxy.
3. Disable public API if not used.
4. Keep only required nodes enabled for Day 1 workflows.

### D. Content + Publishing

1. Generate Day 1 content package (IG + Pinterest + Threads).
2. Manual publish by operator.
3. Log post IDs/timestamps into replay tracker.

## Fly/OpenClaw Command Skeleton (Operator Runbook)

```bash
# 1) Bootstrap
git clone https://github.com/openclaw/openclaw.git
cd openclaw
fly apps create mj-openclaw
fly volumes create openclaw_data --size 1 --region iad

# 2) Secrets
fly secrets set OPENCLAW_GATEWAY_TOKEN=$(openssl rand -hex 32)
fly secrets set ANTHROPIC_API_KEY=...
fly secrets set OPENAI_API_KEY=...
fly secrets set DISCORD_BOT_TOKEN=...

# 3) Deploy
fly deploy
fly status
fly logs --no-tail

# 4) Security check
openclaw security audit --deep
```

## Decision on Cloud Vendor

For this 5-day sprint:

1. Primary provider: Fly.io (private deployment).
2. Re-evaluate AWS/GCP only after MVP loop proves stable and needs stronger org controls/compliance.

## Risks and Controls

1. IG Business/API not ready:
   - Continue manual IG publishing; do not block system rollout.
2. Token leakage:
   - Rotate token immediately and re-run audit.
3. Scope creep into auto-publish:
   - Explicitly blocked in MVP.

## Day 1 Exit Criteria

1. OpenClaw deployment strategy locked and documented (this file).
2. Secure baseline checklist marked complete.
3. Day 1 publish package delivered.
4. Manual posts executed and replay fields captured.

## Sources (official docs)

1. OpenClaw Fly deployment: https://docs.openclaw.ai/install/fly
2. OpenClaw gateway security model: https://docs.openclaw.ai/gateway/security
3. OpenClaw Discord channel setup: https://docs.openclaw.ai/channels/discord
4. OpenClaw cloud install index (for provider options): https://docs.openclaw.ai/install/
5. n8n security overview: https://docs.n8n.io/hosting/securing/overview/
6. n8n SSL setup: https://docs.n8n.io/hosting/securing/set-up-ssl/
