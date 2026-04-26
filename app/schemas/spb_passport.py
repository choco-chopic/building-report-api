from typing import Optional, Any
from pydantic import BaseModel, ConfigDict, field_validator


class SpbPassportItem(BaseModel):
    model_config = ConfigDict(extra="allow")

    addr_street: Optional[str] = None
    addr_number: Optional[str] = None
    addr_building: Optional[str] = None
    addr_letter: Optional[str] = None
    addr_district: Optional[str] = None

    comm_type: Optional[str] = None
    comm_num: Optional[str] = None
    comm_room_num: Optional[str] = None

    data_series: Optional[str] = None
    data_buildingdate: Optional[str] = None
    data_reconstructiondate: Optional[str] = None

    data_buildingarea: Optional[float] = None
    data_livingarea: Optional[float] = None
    data_nonolivingarea: Optional[float] = None

    data_stairs: Optional[int] = None
    data_storeys: Optional[int] = None
    data_residents: Optional[int] = None
    data_mansardarea: Optional[float] = None

    eng_heatingcentral: Optional[str] = None
    eng_heatingauto: Optional[str] = None
    eng_heatingfire: Optional[str] = None
    eng_hotwater: Optional[str] = None
    eng_hotwatergas: Optional[str] = None
    eng_hotwaterwood: Optional[str] = None
    eng_electro: Optional[str] = None
    eng_gascentral: Optional[str] = None
    eng_gasnoncentral: Optional[str] = None
    eng_refusechute: Optional[str] = None

    flat_type: Optional[str] = None
    flat_num: Optional[str] = None
    flat_room_num: Optional[str] = None

    internal_num: Optional[int] = None

    lift_exploitfromdate: Optional[str] = None
    lift_reconstructiondate: Optional[str] = None
    lift_repairdate: Optional[str] = None

    outclean_all: Optional[float] = None

    param_crdate: Optional[str] = None
    param_ukname: Optional[str] = None
    param_failure: Optional[str] = None

    repair_year: Optional[str] = None
    repair_job: Optional[str] = None

    rfc_shaftcount: Optional[int] = None
    roof_metalarea: Optional[float] = None
    seng_liftcount: Optional[int] = None
    seng_pzu: Optional[int] = None
    special_basementarea: Optional[float] = None

    number: Optional[int] = None
    address: Optional[str] = None

    @field_validator("*", mode="before")
    @classmethod
    def empty_string_to_none(cls, value: Any) -> Any:
        if value == "":
            return None
        if value == "null":
            return None
        return value


class SpbApiResponse(BaseModel):
    model_config = ConfigDict(extra="allow")

    count: Optional[int] = None
    next: Optional[str] = None
    previous: Optional[str] = None
    results: list[SpbPassportItem] = []