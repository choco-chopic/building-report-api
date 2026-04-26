from typing import Optional
from pydantic import BaseModel, Field


class NormalizedRepair(BaseModel):
    year: int
    job: Optional[str] = None


class NormalizedEngineeringSystems(BaseModel):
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


class NormalizedBuilding(BaseModel):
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

    engineering: NormalizedEngineeringSystems = Field(
        default_factory=NormalizedEngineeringSystems
    )

    repairs: list[NormalizedRepair] = Field(default_factory=list)

    raw_number: Optional[int] = None