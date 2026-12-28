"""Day 3 CLI: multi-turn chat with structured itinerary validation.

Run:  python -m app.main
Commands: /history  show message history | /clear  reset | /exit  quit

Try this experiment:
1. Say: 我叫小明，周六想去武功山
2. Ask: 我刚才说了什么？
It can answer only because YOU send the history every turn.
Then /clear and ask again -- it will no longer know.
"""

from app.agent import format_itinerary, looks_like_itinerary_json, run_agent_turn, validate_with_one_repair
from app.llm import build_llm
from app.prompts import build_system_prompt


def main() -> None:
    llm = build_llm()
    messages: list[dict] = [{"role": "system", "content": build_system_prompt()}]
    print("户外领队助手 Day 4（输入 /exit 退出，/history 看历史，/clear 清空）")

    while True:
        try:
            user_input = input("\n你> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n再见！")
            break
        if not user_input:
            continue
        if user_input == "/exit":
            print("再见！")
            break
        if user_input == "/clear":
            messages = [{"role": "system", "content": build_system_prompt()}]
            print("[历史已清空，模型现在什么都不记得]")
            continue
        if user_input == "/history":
            for i, m in enumerate(messages):
                print(f"{i}. [{m['role']}] {m['content'][:80]}")
            continue

        messages.append({"role": "user", "content": user_input})
        history_len = len(messages)
        try:
            result = run_agent_turn(llm, messages)
        except Exception as exc:
            print(f"[调用失败] {exc}")
            del messages[history_len - 1:]  # roll back this whole turn
            continue

        for call in result.tool_calls_made:
            print(f"[工具调用] {call}")
        if looks_like_itinerary_json(result.text):
            checked = validate_with_one_repair(llm, messages, result.text)
            if checked.itinerary is not None:
                print(f"\n助手>\n{format_itinerary(checked.itinerary)}")
                print(f"[结构化输出] 校验通过，重试 {checked.retries} 次")
            else:
                print("\n助手> 行程 JSON 校验失败，已重试 1 次仍未通过。")
                print(f"[校验错误] {checked.error}")
        else:
            print(f"\n助手> {result.text}")
        if result.prompt_tokens is not None:
            print(
                f"[tokens] prompt={result.prompt_tokens} "
                f"completion={result.completion_tokens} model={result.model}"
            )


if __name__ == "__main__":
    main()
