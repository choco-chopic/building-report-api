import math
from datetime import datetime

from app.models.building import Building
from app.schemas.wear import WearCalculationDetails, WearCalculationResponse
from app.models.building_series import BuildingSeries

DEFAULT_SERVICE_LIFE = 125


def clamp(value: float, min_value: float, max_value: float) -> float:
    return max(min_value, min(value, max_value))


def normalize_series(series: str | None) -> str:
    if not series:
        return ""

    return (
        series.strip()
        .lower()
        .replace(" ", "")
        .replace("-", "")
        .replace("–", "")
        .replace("—", "")
    )


def get_service_life_by_series(
    series: str | None,
    series_reference: BuildingSeries | None = None,
) -> int:
    if series_reference is not None:
        return series_reference.service_life

    return DEFAULT_SERVICE_LIFE


def get_series_coefficient(
    series: str | None,
    series_reference: BuildingSeries | None = None,
) -> float:
    if series_reference is not None:
        return series_reference.series_coefficient

    if not series:
        return 5.0

    return 2.0


def get_storeys_coefficient(storeys_count: int | None) -> float:
    if storeys_count is None:
        return 0.0

    if storeys_count <= 2:
        return 3.0

    if 3 <= storeys_count <= 5:
        return 2.0

    if 6 <= storeys_count <= 9:
        return 1.0

    return 0.0


def get_density_coefficient(residents_count: int | None, living_area: float | None) -> float:
    if residents_count is None or living_area is None or living_area <= 0:
        return 0.0

    density = residents_count / living_area

    # Жителей на 1 м² жилой площади.
    if density > 0.08:
        return 4.0

    if density > 0.06:
        return 2.0

    if density > 0.04:
        return 1.0

    return 0.0


def get_engineering_coefficient(building: Building) -> float:
    """
    Простейшая оценка инженерных систем.
    Чем больше отсутствующих базовых систем, тем выше поправка.
    """
    coefficient = 0.0

    if building.heating_central is False and building.heating_auto is False:
        coefficient += 3.0

    if building.hot_water is False:
        coefficient += 2.0

    if building.electro is False:
        coefficient += 5.0

    if building.gas_central is False and building.gas_noncentral is False:
        coefficient += 1.0

    return coefficient


def get_repair_weight(job: str | None) -> float:
    """
    Упрощённая оценка влияния ремонта.
    На следующем этапе это лучше вынести в справочник типов работ.
    """
    if not job:
        return 1.0

    text = job.lower()

    if "полная замена" in text:
        return 5.0

    if "замена" in text:
        return 3.0

    if "ремонт" in text:
        return 2.0

    if "восстановление" in text:
        return 2.0

    if "заделка" in text:
        return 1.0

    if "очистка" in text:
        return 0.5

    return 1.0


def calculate_repair_reduction(building: Building, current_year: int) -> float:
    """
    K_repair = sum(w_k * exp(-lambda * (Y_now - Y_k)))

    Чем старее ремонт, тем меньше его влияние.
    """
    lambda_value = 0.05

    total = 0.0

    for repair in building.repairs:
        age = max(0, current_year - repair.year)
        weight = get_repair_weight(repair.job)

        total += weight * math.exp(-lambda_value * age)

    return round(total, 2)


def calculate_reconstruction_reduction(
    reconstruction_year: int | None,
    current_year: int,
) -> float:
    """
    K_recon = 15 * exp(-mu * (Y_now - Y_recon))
    """
    if reconstruction_year is None:
        return 0.0

    mu_value = 0.04
    age = max(0, current_year - reconstruction_year)

    return round(15.0 * math.exp(-mu_value * age), 2)


def get_wear_level(wear_percent: float) -> tuple[str, str]:
    if wear_percent < 30:
        return "low", "Низкий расчётный износ"

    if wear_percent < 60:
        return "medium", "Средний расчётный износ"

    if wear_percent < 80:
        return "high", "Высокий расчётный износ"

    return "critical", "Критический расчётный износ"


def calculate_building_wear(
    building: Building,
    series_reference: BuildingSeries | None = None,
) -> WearCalculationResponse:
    current_year = datetime.utcnow().year

    warnings: list[str] = []
    factors: list[str] = []

    if building.build_year is None:
        warnings.append("Отсутствует год постройки. Расчёт по возрасту невозможен.")
        age_wear = 0.0
    else:
        service_life = get_service_life_by_series(
        building.series,
        series_reference=series_reference,
        )
        age = max(0, current_year - building.build_year)
        age_wear = 100.0 * age / service_life

        factors.append(f"Возраст здания: {age} лет")

    service_life = get_service_life_by_series(building.series)

    if not building.series:
        warnings.append("Отсутствует серия здания. Использован срок службы по умолчанию.")
    elif series_reference is None:
        warnings.append(
        "Серия здания не найдена в справочнике. Использованы значения по умолчанию."
        )

    if building.living_area is None:
        warnings.append("Отсутствует жилая площадь. Поправка по плотности проживания не учтена.")

    if building.residents_count is None:
        warnings.append("Отсутствует количество жильцов. Поправка по плотности проживания не учтена.")

    factors.append(f"Серия: {building.series or 'не указана'}")
    factors.append(f"Расчётный срок службы: {service_life} лет")
    factors.append(f"Количество ремонтов: {len(building.repairs)}")

    series_coefficient = get_series_coefficient(
        building.series,
        series_reference=series_reference,
    )
    storeys_coefficient = get_storeys_coefficient(building.storeys_count)
    density_coefficient = get_density_coefficient(
        residents_count=building.residents_count,
        living_area=building.living_area,
    )
    engineering_coefficient = get_engineering_coefficient(building)

    repair_reduction = calculate_repair_reduction(
        building=building,
        current_year=current_year,
    )

    reconstruction_reduction = calculate_reconstruction_reduction(
        reconstruction_year=building.reconstruction_year,
        current_year=current_year,
    )

    raw_wear = (
        0.85 * age_wear
        + series_coefficient
        + storeys_coefficient
        + density_coefficient
        + engineering_coefficient
        - repair_reduction
        - reconstruction_reduction
    )

    wear_percent = round(clamp(raw_wear, 0.0, 100.0), 2)

    wear_level, wear_level_description = get_wear_level(wear_percent)

    return WearCalculationResponse(
        external_id=building.external_id,
        address=building.address,
        wear_percent=wear_percent,
        wear_level=wear_level,
        wear_level_description=wear_level_description,
        calculation=WearCalculationDetails(
            current_year=current_year,
            build_year=building.build_year,
            service_life=service_life,
            age_wear=round(age_wear, 2),
            series_coefficient=series_coefficient,
            storeys_coefficient=storeys_coefficient,
            density_coefficient=density_coefficient,
            engineering_coefficient=engineering_coefficient,
            repair_reduction=repair_reduction,
            reconstruction_reduction=reconstruction_reduction,
            raw_wear=round(raw_wear, 2),
        ),
        factors=factors,
        warnings=warnings,
    )