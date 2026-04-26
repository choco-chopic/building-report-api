from typing import Optional

from pydantic import BaseModel


class KrtRiskFactor(BaseModel):
    name: str
    score: float
    description: str


class KrtRiskResponse(BaseModel):
    external_id: int
    address: Optional[str]

    risk_score: float
    risk_level: str
    risk_level_description: str

    wear_percent: float

    factors: list[KrtRiskFactor]
    warnings: list[str]
    conclusion: str