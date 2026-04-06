# OpenClaw 与社媒账号后续操作手册

**负责人：** 你  
**支持：** Codex（实现与审计）、ClaudeCode（决策支持）

## A. OpenClaw 配置清单

### A1. 基础准备

1. 先确认部署策略：优先私有化部署，不暴露未鉴权网关。
2. 准备好以下密钥：
   - `OPENCLAW_GATEWAY_TOKEN`
   - 模型服务 key
   - `DISCORD_BOT_TOKEN`
3. 先只追求“能连通、能鉴权、能进 Discord”，不要在这两天扩功能。

完成判定：

1. `openclaw` 服务能启动。
2. 网关请求必须带 token 才能通过。

### A2. Discord 频道接入

1. 在 Discord Bot 设置里开启 `Message Content Intent`。
2. 把 bot 邀请进目标服务器和目标频道。
3. 用 OpenClaw CLI 把目标频道接上。
4. 在 `#mj-command` 里做一次 echo 测试。

完成判定：

1. 机器人能响应指令。
2. 群聊频道的 mention 限制按预期生效。

### A3. 安全加固

1. 所有 secret 只放环境变量或密钥管理器，不写进仓库。
2. 只要 secret 一度出现在不安全地方，就立刻轮换。
3. 跑一遍 OpenClaw 安全审计。

完成判定：

1. 仓库文件里没有明文 secret。
2. 审计结果没有 critical 级问题。

## B. 社媒账号配置清单

### B1. Instagram 与 Threads

1. 把 Instagram 账号切到 Business 或 Professional。
2. 绑定 Facebook Page。
3. 确认 Threads 账号已联通可用。
4. 在手机端确认你能正常手动发帖。

完成判定：

1. IG 能手动发出一条内容。
2. Threads 能手动发出一条内容。

### B2. Pinterest

1. 确认商业账号与 board 都可用。
2. 测试外链跳转，确保 UTM 参数不丢。
3. 发一个带图片和链接的测试 pin。

完成判定：

1. Pin 公开可见。
2. 点击后能打开正确链接，且 UTM 保留。

## C. 每日执行闭环（在配置继续推进时也必须跑）

1. 从最新内容包里选当天待发内容。
2. 手动发布后立刻记录 URL。
3. 在 T+2h 和 T+24h 回填 replay 表。
4. 如果遇到阻塞，立即用固定格式发到 Discord，方便我和 ClaudeCode 接力。

## D. 阻塞反馈模板

把下面这段原样发到 Discord：

```text
[BLOCKER]
time:
stream: openclaw|instagram|threads|pinterest|replay
symptom:
what I already tried:
what I need from Codex:
what I need from ClaudeCode:
```

## E. 故障与补救映射

| 环节 | 失败现象 | 补救动作 | 负责人 |
|---|---|---|---|
| OpenClaw 连接 | 鉴权失败 | 轮换 token -> 重启 -> 重测 | 你 |
| Discord 路由 | 机器人无响应 | 检查 intents 与频道映射 | 你 |
| IG 发帖 | 权限报错 | 检查 Business 状态和 Page 绑定 | 你 |
| Pinterest 发帖 | 链接被吞 | 用明确 URL 字段重发 | 你 |
| Replay 回填 | 缺 URL 行 | 从平台历史记录补录 | 你 |

## F. 每天结束时的 handoff

每天至少同步这四项：

1. 今天实际发了什么
2. 今天哪里卡住了
3. 哪些动作被延后了
4. 明天最重要的 3 个决策点

## G. 你接下来优先顺序

1. 先保证账号能发、链接能记录、回测能回填。
2. 再推进 OpenClaw 的安全连通。
3. 如果今天时间不够，优先保“内容闭环”，不要为了部署完整性牺牲发布与数据采集。
