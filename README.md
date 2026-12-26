# 户外领队智能助手（Outdoor Agent）

面向户外领队的多智能体行程规划与安全决策系统。需求来自真实户外领队场景：
行程规划、安全风险评估、装备清单、户外知识问答。

当前进度：第 1 周 Day 1 —— 命令行多轮对话（手写，无 Agent 框架）。

## 快速开始

```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # 填入你的 API Key；没 Key 时保持 LLM_MOCK=1
python -m app.main
```

运行测试：

```bash
python -m unittest discover -s tests -v
```

## Day 1 实验

1. 输入「我叫小明，周六想去武功山」，再问「我刚才说了什么」——能答对是因为代码每次都把完整历史发给模型。
2. 输入 `/history` 查看 messages 列表；输入 `/clear` 后再问，模型就不知道了。
3. 把 `.env` 里 `LLM_MOCK` 改为 `0` 并填好 Key，切换到真实模型（DeepSeek / 通义千问等 OpenAI 兼容接口均可，改 `LLM_BASE_URL` 与 `LLM_MODEL`）。

## 目录结构

```text
app/
  config.py    配置与密钥（从 .env 读取）
  prompts.py   系统提示词（带版本号）
  llm.py       模型客户端封装（含 Mock 模式）
  main.py      命令行入口（多轮对话）
  schemas.py   Day 3：结构化行程模型
  tools.py     Day 4-5：工具定义
  agent.py     Day 4+：手写 Agent 循环
tests/         测试与需求集
notes/         学习笔记
```

## 安全提醒

`.env` 含 API Key，已写入 `.gitignore`，永远不要提交到 GitHub。
