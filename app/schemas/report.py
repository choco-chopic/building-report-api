from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, ConfigDict


class SavedReportResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    building_id: int
    external_id: int

    address: Optional[str] = None

    wear_percent: float
    wear_level: str

    krt_risk_score: float
    krt_risk_level: str

    final_status: str

    report_data: dict[str, Any]

    created_at: datetime