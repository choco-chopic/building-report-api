from typing import Optional

from pydantic import BaseModel


class WearCalculationDetails(BaseModel):
    current_year: int
    build_year: Optional[int]

    service_life: int

    age_wear: float

    series_coefficient: float
    storeys_coefficient: float
    density_coefficient: float
    engineering_coefficient: float

    repair_reduction: float
    reconstruction_reduction: float

    raw_wear: float


class WearCalculationResponse(BaseModel):
    external_id: int
    address: Optional[str]

    wear_percent: float
    wear_level: str
    wear_level_description: str

    calculation: WearCalculationDetails

    factors: list[str]
    warnings: list[str]