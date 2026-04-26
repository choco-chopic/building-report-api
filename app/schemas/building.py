from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


class BuildingRepairResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    year: int
    job: Optional[str] = None
    created_at: datetime


class BuildingListItemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    external_id: int

    address: Optional[str] = None
    district: Optional[str] = None
    street: Optional[str] = None

    series: Optional[str] = None
    build_year: Optional[int] = None
    reconstruction_year: Optional[int] = None

    storeys_count: Optional[int] = None
    living_area: Optional[float] = None
    residents_count: Optional[int] = None

    management_company: Optional[str] = None


class BuildingResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    external_id: int

    address: Optional[str] = None
    district: Optional[str] = None

    street: Optional[str] = None
    house_number: Optional[str] = None
    building: Optional[str] = None
    letter: Optional[str] = None

    series: Optional[str] = None

    build_year: Optional[int] = None
    reconstruction_year: Optional[int] = None

    building_area: Optional[float] = None
    living_area: Optional[float] = None
    non_living_area: Optional[float] = None
    mansard_area: Optional[float] = None
    basement_area: Optional[float] = None

    stairs_count: Optional[int] = None
    storeys_count: Optional[int] = None
    residents_count: Optional[int] = None

    lift_count: Optional[int] = None
    lift_repair_year: Optional[int] = None
    lift_reconstruction_year: Optional[int] = None

    roof_metal_area: Optional[float] = None

    management_company: Optional[str] = None
    failure_flag: Optional[bool] = None

    heating_central: Optional[bool] = None
    heating_auto: Optional[bool] = None
    heating_fire: Optional[bool] = None

    hot_water: Optional[bool] = None
    hot_water_gas: Optional[bool] = None
    hot_water_wood: Optional[bool] = None

    electro: Optional[bool] = None

    gas_central: Optional[bool] = None
    gas_noncentral: Optional[bool] = None

    refuse_chute: Optional[bool] = None

    raw_number: Optional[int] = None

    created_at: datetime
    updated_at: datetime

    repairs: list[BuildingRepairResponse] = []