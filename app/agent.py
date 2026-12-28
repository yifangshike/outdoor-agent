"""Week 1 Day 4+ TODO: hand-written agent loop (tool calling)."""
"""Day 3: validate structured itinerary output and repair it once.

Flow:
model JSON text -> Pydantic validation -> Itinerary object
                 -> validation error -> ask model to fix -> validate again
"""

import re
from dataclasses import dataclass

from pydantic import ValidationError

from app.schemas import Itinerary

_CODE_FENCE = re.compile(r"^```(?:json)?\s*(.*?)\s*```$", re.DOTALL)


@dataclass
class ItineraryResult:
    itinerary: Itinerary | None
    retries: int
    error: str | None = None

# 2.将回复内容中的 JSON 字段包出来，因为模型可能会把 JSON 字段包在一个代码块里面
def extract_json_text(text: str) -> str:
    """Remove a Markdown code fence if the model added one."""
    stripped = text.strip()
    match = _CODE_FENCE.match(stripped)
    return match.group(1).strip() if match else stripped

# 1.看模型是否输出了一个 JSON 对象，并且包含 "destination" 字段。因为在提问的时候可能信息不全，模型有可能会进行追问，而不是给你一个Json对象，如果开头是destination字段，则转化，如果不是的话，就正常显示
def looks_like_itinerary_json(text: str) -> bool:
    stripped = extract_json_text(text)
    return stripped.startswith("{") and '"destination"' in stripped

# 3.将模型输出的 JSON 字段转化为 Itinerary 对象
def parse_itinerary(text: str) -> Itinerary:
    return Itinerary.model_validate_json(extract_json_text(text))

# 4.验证模型输出的 JSON 字段是否符合 Itinerary 的格式，如果不符合，则让模型修正一次
def validate_with_one_repair(llm, messages: list[dict[str, str]], reply_text: str) -> ItineraryResult:
    """Validate reply_text; on failure, ask the model to repair it once.

    `messages` must already contain the assistant reply. The repair request
    and repaired reply are appended so conversation history stays truthful.
    """
    try:
        return ItineraryResult(itinerary=parse_itinerary(reply_text), retries=0)
    except ValidationError as first_error:
        messages.append(
            {
                "role": "user",
                "content": (
                    "你刚才输出的行程 JSON 没有通过校验。错误如下：\n"
                    f"{first_error}\n"
                    "请只输出修正后的完整 JSON 对象，不要解释，不要使用 Markdown 代码块。"
                ),
            }
        )
        repaired = llm.chat(messages)
        messages.append({"role": "assistant", "content": repaired.text})
        try:
            return ItineraryResult(itinerary=parse_itinerary(repaired.text), retries=1)
        except ValidationError as second_error:
            return ItineraryResult(itinerary=None, retries=1, error=str(second_error))

# 5.将 Itinerary 对象转化为 Markdown 文本，方便用户阅读
def format_itinerary(itinerary: Itinerary) -> str:
    lines = [
        f"目的地：{itinerary.destination}",
        f"日期：{itinerary.date}｜人数：{itinerary.team_size}｜经验：{itinerary.experience_level}",
        "",
        "时间线：",
    ]
    for item in itinerary.schedule:
        note = f"（{item.note}）" if item.note else ""
        lines.append(f"- {item.time} {item.activity} @ {item.location}{note}")
    if itinerary.risks:
        lines.extend(["", "风险与应对：", *[f"- {risk}" for risk in itinerary.risks]])
    if itinerary.gear:
        lines.extend(["", "装备：", *[f"- {gear}" for gear in itinerary.gear]])
    budget = (
        "待确认"
        if itinerary.budget_estimate is None
        else f"约 {itinerary.budget_estimate:g} 元/人"
    )
    lines.extend(["", f"预算：{budget}"])
    return "\n".join(lines)


@dataclass
class AgentTurnResult:
    text: str
    tool_calls_made: list[str]
    prompt_tokens: int | None = None
    completion_tokens: int | None = None
    model: str = ""


# 6.工具调用循环：模型决定调不调工具，这里只负责执行并把结果回传
def run_agent_turn(llm, messages: list[dict], max_tool_rounds: int = 3) -> AgentTurnResult:
    """One user turn, with a hand-written tool-calling loop.

    The model decides whether to call a tool. This function only:
    sends messages + tool list, executes requested tools, appends
    role="tool" results, and asks again until the model answers in text
    or the round limit forces a final answer without tools.
    """
    from app.tools import TOOLS, execute_tool

    tool_calls_made: list[str] = []
    prompt_tokens = 0
    completion_tokens = 0
    has_usage = False
    model = ""

    for round_index in range(max_tool_rounds + 1):
        tools = TOOLS if round_index < max_tool_rounds else None
        result = llm.chat(messages, tools=tools)
        model = result.model
        if result.prompt_tokens is not None:
            has_usage = True
            prompt_tokens += result.prompt_tokens
            completion_tokens += result.completion_tokens or 0

        messages.append(
            result.assistant_message
            or {"role": "assistant", "content": result.text}
        )

        #此时如果模型不调用工具的话, 直接返回结果给
        if not result.tool_calls:
            return AgentTurnResult(
                text=result.text,
                tool_calls_made=tool_calls_made,
                prompt_tokens=prompt_tokens if has_usage else None,
                completion_tokens=completion_tokens if has_usage else None,
                model=model,
            )

        # 执行每个工具调用，拿到结果回传给模型
        for call in result.tool_calls:
            tool_calls_made.append(f"{call['name']}({call['arguments']})")
            tool_result = execute_tool(call["name"], call["arguments"])
            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": call["id"],
                    "content": tool_result,
                }
            )

    # 超过最大轮次，返回提示
    return AgentTurnResult(
        text="工具调用轮次已达上限，暂时无法完成回答。",
        tool_calls_made=tool_calls_made,
        prompt_tokens=prompt_tokens if has_usage else None,
        completion_tokens=completion_tokens if has_usage else None,
        model=model,
    )
