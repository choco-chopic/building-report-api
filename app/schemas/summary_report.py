from typing import Optional

from pydantic import BaseModel

from app.schemas.krt import KrtRiskResponse
from app.schemas.wear import WearCalculationResponse


class SummaryBuildingInfo(BaseModel):
    external_id: int
    address: Optional[str] = None
    district: Optional[str] = None
    series: Optional[str] = None

    build_year: Optional[int] = None
    reconstruction_year: Optional[int] = None

    storeys_count: Optional[int] = None
    living_area: Optional[float] = None
    residents_count: Optional[int] = None

    management_company: Optional[str] = None


class SummaryReportResponse(BaseModel):
    building: SummaryBuildingInfo

    wear: WearCalculationResponse
    krt_risk: KrtRiskResponse

    final_status: str
    final_status_description: str

    conclusion: str
    recommendations: list[str]
    warnings: list[str]