# Day 1 执行方案（2026-04-04）

## 范围（仅限 MVP）

1. 先确定 OpenClaw 最安全的云端部署路径。
2. 保持人工发布，不做自动发布。
3. 交付当日可直接发布的内容包。
4. 建立支持次日迭代的 replay 追踪结构。

## 部署决策

### 推荐供应商：Fly.io（私有部署模式）

原因：

1. OpenClaw 官方有一手 Fly 部署文档，且包含私有加固路径。
2. Fly 支持私有网络、私有地址与 WireGuard 访问模式。
3. Fly 默认支持加密 secret 与加密 volume，能降低 Day 1 的安全失误概率。

### 为什么 MVP 不走“更简单的公网部署”

Fly 公网默认部署虽然省事，但 OpenClaw 文档明确提醒这会提升可发现性。对这个项目来说，我们优先选择私有化部署，更符合个人 AI 助手的信任边界。

### 云服务供应商评估（Day 1 结论）

| 选项 | 对当前 MVP 的安全姿态 | 可落地速度 | 结论 |
|---|---|---|---|
| Fly.io 私有部署 | 强：私网、私有地址、加密 secret / volume，且有 OpenClaw 官方私有部署指引 | 快（数小时级） | **当前选择** |
| GCP（Cloud Run 路线） | 长期控制能力强，但对当前项目 Day 1 来说接入更重 | 中 | 延后 |
| Railway 快速部署 | 上手快，但默认更偏公网暴露，需要额外加固控制面隔离 | 快 | 当前不选 |

## OpenClaw 特有安全约束

1. OpenClaw 网关安全模型默认是一条单一信任边界，不是多租户共享边界。
2. CLI 初始化流程默认会阻止“无鉴权的非回环地址绑定”。
3. 频道集成必须尽量缩范围；Discord 群组频道默认建议启用 mention 才响应。

## Day 1 安全基线（不可妥协）

1. 一个网关只服务一个明确的信任边界。
2. 优先私有部署，不暴露控制面公网入口。
3. `gateway.auth.mode = token`，token 必须足够长且随机。
4. secret 只放环境变量或 vault，不写进 `openclaw.json`。
5. 初始接通后必须跑 `openclaw security audit`。
6. Discord 群聊频道默认启用 mention 才响应。
7. n8n 走 SSL / 反向代理；不用的公开 API 直接关掉。

## Day 1 任务板

### A. 基础设施与安全

1. 创建 Fly 应用与加密 volume。
2. 配置 secret：
   - `OPENCLAW_GATEWAY_TOKEN`
   - 模型服务 key
   - `DISCORD_BOT_TOKEN`
3. 部署 OpenClaw 网关。
4. 确认私网连通与鉴权门禁正常。
5. 跑 `openclaw security audit --deep`。

### B. Discord 与频道操作

1. 配置 Discord bot intents（需要 Message Content）。
2. 通过 CLI 添加频道账号。
3. 在 `#mj-command` 与 `#mj-insights` 做响应链路测试。
4. 为 guild 频道设置 mention 限制。

### C. n8n 的安全优先初始化（不扩 scope）

1. 拉起最小可用的 n8n 实例。
2. 通过反向代理启用 SSL。
3. 如果没用到公开 API，就直接关闭。
4. Day 1 只保留必要节点，不做额外工作流扩张。

### D. 内容与发布

1. 生成 Day 1 内容包（IG + Pinterest + Threads）。
2. 由操作者手动发布。
3. 把 post ID / 时间戳记录进 replay tracker。

## Fly / OpenClaw 命令骨架（操作手册）

```bash
# 1) 初始化
git clone https://github.com/openclaw/openclaw.git
cd openclaw
fly apps create mj-openclaw
fly volumes create openclaw_data --size 1 --region iad

# 2) 配 secret
fly secrets set OPENCLAW_GATEWAY_TOKEN=$(openssl rand -hex 32)
fly secrets set ANTHROPIC_API_KEY=...
fly secrets set OPENAI_API_KEY=...
fly secrets set DISCORD_BOT_TOKEN=...

# 3) 部署
fly deploy
fly status
fly logs --no-tail

# 4) 安全检查
openclaw security audit --deep
```

## 云服务决策结论

对于本轮 5 天冲刺：

1. 主供应商：Fly.io（私有部署）
2. 只有当 MVP 闭环稳定后，再重新评估 AWS / GCP 这类更重的组织级控制方案

## 风险与控制

1. IG Business / API 尚未就绪：
   - 继续人工发布，不阻塞整体系统推进。
2. Token 泄露：
   - 立刻轮换，并重新跑安全审计。
3. Scope creep 滑向自动发布：
   - 在 MVP 内明确禁止。

## Day 1 退出标准

1. OpenClaw 部署策略已经锁定并记录完成（即本文件）
2. 安全基线清单已确认
3. Day 1 内容包已交付
4. 人工发布已执行，且 replay 字段已开始记录

## 参考来源（官方文档）

1. OpenClaw Fly 部署：<https://docs.openclaw.ai/install/fly>
2. OpenClaw 网关安全模型：<https://docs.openclaw.ai/gateway/security>
3. OpenClaw Discord 频道接入：<https://docs.openclaw.ai/channels/discord>
4. OpenClaw 云端安装索引：<https://docs.openclaw.ai/install/>
5. n8n 安全概览：<https://docs.n8n.io/hosting/securing/overview/>
6. n8n SSL 设置：<https://docs.n8n.io/hosting/securing/set-up-ssl/>
