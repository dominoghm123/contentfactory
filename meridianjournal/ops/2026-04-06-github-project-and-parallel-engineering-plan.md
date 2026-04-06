# MeridianJournal 仓库协同与并行工程方案（压缩版）

**日期：** 2026-04-06  
**上下文：** 当前只剩今明两天执行窗口（2026-04-06 至 2026-04-07）  
**协作主仓库：** `dominoghm123/contentfactory`

## 0. 当前目标重新锁定

1. 当前目标不再是“搭一个完整平台”，而是“证明内容生产闭环可以稳定跑通，并留下可复用证据”。
2. 这两天的最小交付单元只有四个：
   - 内容生产
   - 内容管理
   - 手动分发
   - 数据回测与下一步决策
3. 范围控制原则：
   - 不新增会阻塞执行的新平台接入
   - 不做自动发布
   - 不把 OpenClaw 生产化上线作为这两天的硬阻塞项
4. 当前执行姿态：
   - CEO 视角：`SCOPE REDUCTION`
   - 工程视角：小步快跑、证据优先、并行推进

## 1. 仓库、分支、worktree 的关系

你前面卡住的核心点，其实不是 GitHub 用法复杂，而是概念层混在了一起。我们现在统一成下面这一套：

1. **仓库（Repository）**
   - `dominoghm123/contentfactory`
   - 它是唯一远程主仓，所有代码、文档、脚本、演示界面都回到这里。
2. **分支（Branch）**
   - 每条任务流单独开分支。
   - 分支是“工作主题”，不是“项目看板”。
3. **worktree**
   - 同一个仓库可以在本地切出多个独立目录，每个目录绑定一个分支。
   - 这就是你说的 Codex/ClaudeCode 并行推进最适合的方式。

一句话理解：

`contentfactory 仓库` 是唯一主线，`分支` 负责隔离任务，`worktree` 负责让多个人或多条流同时开工。

## 2. 为什么舍弃 GitHub Project

这轮先不需要 Project，原因很直接：

1. 两天窗口太短，再加一层看板会增加维护成本。
2. 你当前最需要的是“可推进”和“可回溯”，不是“更复杂的任务展示”。
3. 我们已经有足够好的替代组合：
   - 仓库目录结构
   - 分支命名
   - handoff 文档
   - replay 表
   - Discord 指令流

所以现在的源头真相统一为：

1. 远程协作：`contentfactory` 仓库
2. 执行状态：`meridianjournal/ops/` 下的中文操作文档
3. 运行证据：`meridianjournal/day2/replay/` 下的 CSV 与 memo
4. 演示结果：`meridianjournal/demo/loop-console/`

## 3. 推荐的仓库内组织方式

建议继续把 MeridianJournal 作为 `contentfactory` 中的第一个标准化项目目录：

```text
contentfactory/
  meridianjournal/
    day1/
    day2/
    demo/
    ops/
```

其中：

1. `ops/`
   - 放规则、流程、手册、协作文档
2. `day1/`、`day2/`
   - 放阶段性交付物、内容包、回测表、决策 memo
3. `demo/`
   - 放演示界面与演示素材

后续如果你再孵化第二个项目，建议直接平级新增目录，而不是拆仓：

```text
contentfactory/
  meridianjournal/
  project-b/
  project-c/
```

## 4. Codex / ClaudeCode / 你 的并行分工

### 你

1. OpenClaw 部署与账号开通
2. 平台手动发布
3. 发布链接与时间记录
4. 现实世界阻塞反馈

### 我（Codex）

1. 开发与审计主力
2. 内容工作流固化
3. 文档、脚本、回测结构维护
4. 演示界面交付

### ClaudeCode

1. 决策协同
2. 选题、封面、语气与定位判断
3. 对次日策略进行 challenge 和校正

## 5. worktree 并行开发建议

后续统一用“一任务一分支、一分支一 worktree”的策略。

```bash
cd /Users/dqc76/Documents/Incubation\ Project\|孵化\&闭环潜力项目/contentfactory

# 创建任务分支
git branch codex/mj-demo-ui
git branch codex/mj-replay-hardening
git branch claude/mj-style-decision

# 创建对应 worktree
git worktree add ../cf-mj-demo-ui codex/mj-demo-ui
git worktree add ../cf-mj-replay codex/mj-replay-hardening
git worktree add ../cf-mj-style claude/mj-style-decision
```

命名规则建议：

1. `codex/...`：实现、脚本、界面、回测相关
2. `claude/...`：策略、风格、判断、文案方向相关
3. 一个 worktree 只给一个人或一条任务流，不共享编辑目录

## 6. 这两天的任务拆法（可并行、低冲突）

1. `T1` 内容包 v3 和封面风格收敛：我负责
2. `T2` 手动发布与 URL 回填：你负责
3. `T3` T+2h / T+24h 数据回填：你负责
4. `T4` 回测审计与决策 memo：我负责
5. `T5` OpenClaw 部署与 token 安全：你负责
6. `T6` 演示 UI 拼装与文案接线：我负责
7. `T7` 次轮是否扩自动化：你和 ClaudeCode 一起决策

## 7. 远程仓库提交原则

从现在开始，所有需要共享和沉淀的内容都提交到：

- 远程仓库：[`dominoghm123/contentfactory`](https://github.com/dominoghm123/contentfactory)

提交原则：

1. 每个任务流独立 commit，不把无关改动揉在一起。
2. 优先提交可审阅的“阶段性资产”：
   - 中文说明文档
   - 内容包
   - 回测表
   - 演示页
3. 当前不依赖 GitHub Project；以 PR、commit、文档路径做沟通锚点。

## 8. 接下来如何推进（最实用版本）

### 今天你做的事

1. 继续推进 OpenClaw 私有部署和账号开通
2. 按内容包手动发布 IG / Pinterest / Threads
3. 发布后立即补 `publish_url` 和时间戳
4. 到 T+2h 回填首轮数据

### 今天我做的事

1. 继续把执行文档统一中文化
2. 收敛 IG / Pinterest 封面与文案风格
3. 固化 MVP 内容生产工作流
4. 为明天的闭环演示准备 UI 和说明层

### 明天一起收口的事

1. 根据今晚上和明早的数据做一次明确策略调整
2. 产出 `2-Day Replay Decision Memo`
3. 完成一个可演示的闭环界面：
   - 内容生产
   - 内容管理
   - 手动分发（明确标注“自动发布待上线”）
   - 数据回测

## 9. 这轮明确不做

1. 不做 GitHub Project 看板配置
2. 不做多仓拆分
3. 不做自动发布
4. 不做新的工作流平台扩容
5. 不做完整 BI 看板

## 10. 当前已经存在、直接复用的资产

1. 两天压缩执行计划
2. Day2 内容包与图片资产
3. Replay CSV 与决策 memo 模板
4. OpenClaw 部署安全说明
5. 演示页骨架

这意味着我们现在不需要“重新设计系统”，只需要继续把现有闭环跑通、补齐证据、稳定协作接口。
