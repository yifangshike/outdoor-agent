"""Day 3 TODO: Pydantic itinerary models (structured output)."""
"""Day 3：结构化行程模型。

对照前端概念：
- class Itinerary(BaseModel) ≈ TypeScript interface，定义字段和类型
- model_validate_json() ≈ Zod 的 parse()，在运行时真正校验数据
"""

from pydantic import BaseModel, Field


class ScheduleItem(BaseModel):
    """行程中的一个时间节点。"""

    time: str = Field(description="时间，如 07:30")
    activity: str = Field(description="活动内容，如 集合出发")
    location: str = Field(description="地点")
    note: str = Field(default="", description="备注，可为空")


class Itinerary(BaseModel):
    """一份结构化行程。字段缺失或类型错误时校验会失败。"""

    destination: str = Field(description="目的地")
    date: str = Field(description="出发日期")
    team_size: int = Field(gt=0, description="队伍人数，必须大于 0")
    experience_level: str = Field(description="经验水平：新手 / 进阶 / 资深")
    schedule: list[ScheduleItem] = Field(description="时间线，至少包含集合与返程")
    risks: list[str] = Field(default_factory=list, description="风险与应对")
    gear: list[str] = Field(default_factory=list, description="装备清单")
    budget_estimate: float | None = Field(default=None, description="人均预算估算（元），未知时为 null")