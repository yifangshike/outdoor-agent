"""Day 4: tool definitions.

A tool has two halves:
1. The Python function that really runs (get_weather).
2. The description sent to the model in the API `tools` parameter
   (TOOLS below), so the model knows when and how to call it.
"""


import json
from datetime import date as _date

import httpx

# Open-Meteo 返回的天气是数字代码，要翻译成中文
_WEATHER_CODES = {
    0: "晴", 1: "大部晴朗", 2: "多云", 3: "阴",
    45: "雾", 48: "雾凇",
    51: "毛毛雨", 53: "毛毛雨", 55: "毛毛雨",
    61: "小雨", 63: "中雨", 65: "大雨",
    71: "小雪", 73: "中雪", 75: "大雪",
    80: "阵雨", 81: "阵雨", 82: "暴雨",
    95: "雷阵雨", 96: "雷阵雨伴冰雹", 99: "雷阵雨伴冰雹",
}


def _geocode(city: str) -> dict | None:
    """把地名换成经纬度，找不到返回 None。"""
    response = httpx.get(
        "https://geocoding-api.open-meteo.com/v1/search",
        params={"name": city, "count": 1, "language": "zh"},
        timeout=10,
    )
    response.raise_for_status()
    results = response.json().get("results") or []
    return results[0] if results else None


def get_weather(city: str, date: str) -> dict:
    try:
        target = _date.fromisoformat(date)
    except ValueError:
        return {"error": f"日期格式不对: {date}，请用 YYYY-MM-DD 格式重试"}

    try:
        place = _geocode(city)
        if place is None:
            return {"error": f"找不到地点: {city}，请换个更具体的地名重试"}

        response = httpx.get(
            "https://api.open-meteo.com/v1/forecast",
            params={
                "latitude": place["latitude"],
                "longitude": place["longitude"],
                "daily": "weather_code,temperature_2m_max,temperature_2m_min,"
                         "precipitation_sum,precipitation_probability_max,"
                         "wind_speed_10m_max",
                "timezone": "Asia/Shanghai",
                "start_date": target.isoformat(),
                "end_date": target.isoformat(),
            },
            timeout=10,
        )
        response.raise_for_status()
        daily = response.json()["daily"]
    except httpx.HTTPError as exc:
        return {"error": f"天气服务请求失败: {exc}，请稍后重试"}

    return {
        "city": city,
        "resolved_place": place.get("name"),
        "date": target.isoformat(),
        "condition": _WEATHER_CODES.get(daily["weather_code"][0], "未知"),
        "temperature_max_c": daily["temperature_2m_max"][0],
        "temperature_min_c": daily["temperature_2m_min"][0],
        "rainfall_mm": daily["precipitation_sum"][0],
        "rain_probability_percent": daily["precipitation_probability_max"][0],
        "wind_max_kmh": daily["wind_speed_10m_max"][0],
        "source": "open-meteo",
    }


# Sent to the model as the API `tools` parameter. The description is an
# instruction to the model: it decides whether to call based on this text.
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": (
                "查询指定地点指定日期的天气，包括天气状况、温度、降雨量和风力。"
                "当用户询问天气，或规划行程需要天气信息判断安全性时使用。"
                "不要凭记忆编造天气，需要天气数据时调用本工具。"
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "地点名称，如 武功山、武汉",
                    },
                    "date": {
                        "type": "string",
                        "description": "日期，如 周六、2027-01-09",
                    },
                },
                "required": ["city", "date"],
            },
        },
    }
]

_FUNCTIONS = {
    "get_weather": get_weather,
}


def execute_tool(name: str, arguments_json: str) -> str:
    """Run one tool call and return its result as a JSON string.

    Errors are returned as text instead of raising, so the model can
    read the error and fix its next call (same idea as Day 3 repair).
    """
    function = _FUNCTIONS.get(name)
    if function is None:
        return json.dumps({"error": f"未知工具: {name}"}, ensure_ascii=False)
    try:
        arguments = json.loads(arguments_json)
    except json.JSONDecodeError as exc:
        return json.dumps(
            {"error": f"参数不是合法 JSON: {exc}，请修正后重试"},
            ensure_ascii=False,
        )
    try:
        result = function(**arguments)
    except TypeError as exc:
        return json.dumps(
            {"error": f"参数不正确: {exc}，请按工具说明修正后重试"},
            ensure_ascii=False,
        )
    return json.dumps(result, ensure_ascii=False)
