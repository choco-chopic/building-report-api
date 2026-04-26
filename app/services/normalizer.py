import re
from typing import Optional

from app.schemas.spb_passport import SpbPassportItem
from app.schemas.normalized_building import (
    NormalizedBuilding,
    NormalizedEngineeringSystems,
    NormalizedRepair,
)


def parse_bool_flag(value: Optional[str]) -> Optional[bool]:
    """
    API часто отдаёт признаки инженерных систем строками:
    '1' — есть,
    '0' — нет,
    None — неизвестно.
    """
    if value is None:
        return None

    value = str(value).strip()

    if value == "1":
        return True

    if value == "0":
        return False

    return None


def parse_year(value: Optional[str]) -> Optional[int]:
    """
    Достаёт первый год из строки.

    Примеры:
    '1873' -> 1873
    '2012-02-10' -> 2012
    '2024 - 12шт; 2023 - 20шт' -> 2024
    None -> None
    """
    if value is None:
        return None

    value = str(value).strip()

    if not value:
        return None

    match = re.search(r"\b(18|19|20)\d{2}\b", value)

    if not match:
        return None

    return int(match.group(0))


def parse_int(value: object) -> Optional[int]:
    if value is None:
        return None

    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def parse_float(value: object) -> Optional[float]:
    if value is None:
        return None

    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def parse_repairs(
    repair_year: Optional[str],
    repair_job: Optional[str],
) -> list[NormalizedRepair]:
    """
    Пример из API:

    repair_year:
    '2003;2006;2006;2016'

    repair_job:
    'Очистка;Полная замена;Ремонт каркаса;Заделка трещин'

    Важно:
    количество годов и работ может не совпадать.
    Поэтому обрабатываем аккуратно.
    """
    if not repair_year:
        return []

    years_raw = [item.strip() for item in repair_year.split(";") if item.strip()]

    jobs_raw: list[str] = []
    if repair_job:
        jobs_raw = [item.strip() for item in repair_job.split(";") if item.strip()]

    repairs: list[NormalizedRepair] = []

    for index, year_raw in enumerate(years_raw):
        year = parse_year(year_raw)

        if year is None:
            continue

        job = jobs_raw[index] if index < len(jobs_raw) else None

        repairs.append(
            NormalizedRepair(
                year=year,
                job=job,
            )
        )

    return repairs


def normalize_spb_passport_item(item: SpbPassportItem) -> NormalizedBuilding:
    engineering = NormalizedEngineeringSystems(
        heating_central=parse_bool_flag(item.eng_heatingcentral),
        heating_auto=parse_bool_flag(item.eng_heatingauto),
        heating_fire=parse_bool_flag(item.eng_heatingfire),
        hot_water=parse_bool_flag(item.eng_hotwater),
        hot_water_gas=parse_bool_flag(item.eng_hotwatergas),
        hot_water_wood=parse_bool_flag(item.eng_hotwaterwood),
        electro=parse_bool_flag(item.eng_electro),
        gas_central=parse_bool_flag(item.eng_gascentral),
        gas_noncentral=parse_bool_flag(item.eng_gasnoncentral),
        refuse_chute=parse_bool_flag(item.eng_refusechute),
    )

    return NormalizedBuilding(
        external_id=item.number,

        address=item.address,
        district=item.addr_district,

        street=item.addr_street,
        house_number=item.addr_number,
        building=item.addr_building,
        letter=item.addr_letter,

        series=item.data_series,
        build_year=parse_year(item.data_buildingdate),
        reconstruction_year=parse_year(item.data_reconstructiondate),

        building_area=parse_float(item.data_buildingarea),
        living_area=parse_float(item.data_livingarea),
        non_living_area=parse_float(item.data_nonolivingarea),
        mansard_area=parse_float(item.data_mansardarea),
        basement_area=parse_float(item.special_basementarea),

        stairs_count=parse_int(item.data_stairs),
        storeys_count=parse_int(item.data_storeys),
        residents_count=parse_int(item.data_residents),

        lift_count=parse_int(item.seng_liftcount),
        lift_repair_year=parse_year(item.lift_repairdate),
        lift_reconstruction_year=parse_year(item.lift_reconstructiondate),

        roof_metal_area=parse_float(item.roof_metalarea),

        management_company=item.param_ukname,
        failure_flag=parse_bool_flag(item.param_failure),

        engineering=engineering,

        repairs=parse_repairs(
            repair_year=item.repair_year,
            repair_job=item.repair_job,
        ),

        raw_number=item.number,
    )