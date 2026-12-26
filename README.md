# 户外领队智能助手（Outdoor Agent）

面向户外活动发起人 / 领队的多智能体行程规划与安全决策系统。需求来自真实户外领队的工作流访谈：选线评估、天气与安全红线、装备清单、出发前确认。

当前进度：第 1 周 Day 2 —— 命令行多轮对话（手写，无 Agent 框架）+ 系统提示词 v2。

## 已完成

- **Day 1：最小 Agent 骨架**
  - 手写多轮对话：`messages` 历史管理、`/history` 查看、`/clear` 清空
  - 模型客户端封装，支持 Mock 模式与 OpenAI 兼容接口（DeepSeek / 通义千问等）
  - 配置与密钥从 `.env` 读取，`.env` 已加入 `.gitignore`

- **Day 2：提示词工程与评测闭环**
  - 用 10 条用例测出 v1 基线：8 通过、1 部分通过、1 不通过
  - 失败模式：追问过多、回答过长、没有职责边界（会写情诗）
  - 访谈真实领队后把规则写进 v2：短线户外攻略 / 长线旅游攻略两种输出、选线必查（爬升、难度共识、多数人用时、大巴、封山、停车、天气）、中雨以上换点、场景化装备、出发前一晚确认人数 / 集合点 / 保险
  - v2 回归重点 5 条用例，修复追问过多与无边界问题；其余 5 条待评测脚本一键补跑

## 快速开始

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS / Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # 填入 API Key；没 Key 时保持 LLM_MOCK=1
python -m app.main
```

运行测试：

```bash
python -m unittest discover -s tests -v
```

## 目录结构

```text
app/
  config.py    配置与密钥（从 .env 读取）
  prompts.py   系统提示词（带版本号，当前 v2）
  llm.py       模型客户端封装（含 Mock 模式）
  main.py      命令行入口（多轮对话）
  schemas.py   Day 3：结构化行程模型
  tools.py     Day 4-5：工具定义
  agent.py     Day 4+：手写 Agent 循环
tests/         测试与需求集
notes/         学习笔记
```

## 下一步

Day 3：结构化输出——把行程变成前端可渲染的 JSON，并做校验与失败重试。

## 安全提醒

`.env` 含 API Key，已写入 `.gitignore`，永远不要提交到 GitHub。
