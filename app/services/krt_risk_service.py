from datetime import datetime

from app.models.building import Building
from app.models.building_series import BuildingSeries
from app.schemas.krt import KrtRiskFactor, KrtRiskResponse
from app.schemas.wear import WearCalculationResponse


def get_latest_repair_year(building: Building) -> int | None:
    if not building.repairs:
        return None

    return max(repair.year for repair in building.repairs)


def get_krt_risk_level(score: float) -> tuple[str, str]:
    if score < 30:
        return "low", "Низкий оценочный риск КРТ"

    if score < 60:
        return "medium", "Средний оценочный риск КРТ"

    if score < 80:
        return "high", "Высокий оценочный риск КРТ"

    return "very_high", "Очень высокий оценочный риск КРТ"


def calculate_krt_risk(
    building: Building,
    wear_result: WearCalculationResponse,
    series_reference: BuildingSeries | None = None,
) -> KrtRiskResponse:
    current_year = datetime.utcnow().year

    warnings: list[str] = []
    factors: list[KrtRiskFactor] = []

    score = 0.0

    # 1. Год постройки.
    if building.build_year is None:
        warnings.append("Отсутствует год постройки. Возрастной фактор КРТ не учтён.")
    else:
        if 1957 <= building.build_year <= 1970:
            value = 30.0
            score += value
            factors.append(
                KrtRiskFactor(
                    name="build_year",
                    score=value,
                    description=(
                        f"Год постройки {building.build_year}: дом попадает "
                        "в период массовой хрущёвской застройки 1957–1970 годов."
                    ),
                )
            )
        elif 1950 <= building.build_year <= 1975:
            value = 18.0
            score += value
            factors.append(
                KrtRiskFactor(
                    name="build_year",
                    score=value,
                    description=(
                        f"Год постройки {building.build_year}: дом близок "
                        "к периоду массовой типовой застройки."
                    ),
                )
            )
        elif building.build_year < 1950:
            value = 10.0
            score += value
            factors.append(
                KrtRiskFactor(
                    name="build_year",
                    score=value,
                    description=(
                        f"Год постройки {building.build_year}: дом старый, "
                        "но не относится к базовому периоду хрущёвской панельной застройки."
                    ),
                )
            )
        else:
            value = 0.0
            factors.append(
                KrtRiskFactor(
                    name="build_year",
                    score=value,
                    description=(
                        f"Год постройки {building.build_year}: возрастной фактор "
                        "не повышает риск КРТ."
                    ),
                )
            )

    # 2. Серия и тип конструкции.
    if series_reference is None:
        if building.series:
            warnings.append(
                "Серия здания не найдена в справочнике. Фактор панельной/типовой серии учтён ограниченно."
            )
        else:
            warnings.append("Отсутствует серия здания. Фактор серии не учтён.")

        series_text = (building.series or "").lower()

        if "335" in series_text or "507" in series_text or "504" in series_text:
            value = 20.0
            score += value
            factors.append(
                KrtRiskFactor(
                    name="series",
                    score=value,
                    description=f"Серия {building.series}: похожа на массовую типовую серию.",
                )
            )
    else:
        if series_reference.is_panel and series_reference.is_typical:
            value = 25.0
            score += value
            factors.append(
                KrtRiskFactor(
                    name="series",
                    score=value,
                    description=(
                        f"Серия {building.series}: панельная типовая серия, "
                        "что существенно повышает риск КРТ."
                    ),
                )
            )
        elif series_reference.is_typical:
            value = 10.0
            score += value
            factors.append(
                KrtRiskFactor(
                    name="series",
                    score=value,
                    description=(
                        f"Серия {building.series}: типовая серия, "
                        "но не отмечена как панельная."
                    ),
                )
            )
        else:
            value = 0.0
            factors.append(
                KrtRiskFactor(
                    name="series",
                    score=value,
                    description=(
                        f"Серия {building.series}: по справочнику не относится "
                        "к панельной типовой застройке."
                    ),
                )
            )

    # 3. Этажность.
    if building.storeys_count is None:
        warnings.append("Отсутствует этажность. Фактор этажности не учтён.")
    else:
        if 3 <= building.storeys_count <= 5:
            value = 15.0
            score += value
            factors.append(
                KrtRiskFactor(
                    name="storeys",
                    score=value,
                    description=(
                        f"Этажность {building.storeys_count}: характерна для "
                        "малоэтажной массовой застройки."
                    ),
                )
            )
        elif building.storeys_count <= 2:
            value = 8.0
            score += value
            factors.append(
                KrtRiskFactor(
                    name="storeys",
                    score=value,
                    description=(
                        f"Этажность {building.storeys_count}: малая этажность, "
                        "но не классический признак хрущёвской МКД-застройки."
                    ),
                )
            )
        else:
            value = 0.0
            factors.append(
                KrtRiskFactor(
                    name="storeys",
                    score=value,
                    description=(
                        f"Этажность {building.storeys_count}: фактор этажности "
                        "не повышает риск КРТ."
                    ),
                )
            )

    # 4. Физический износ.
    wear_percent = wear_result.wear_percent

    if wear_percent >= 80:
        value = 20.0
        score += value
        factors.append(
            KrtRiskFactor(
                name="wear",
                score=value,
                description=f"Расчётный износ {wear_percent}%: критический уровень.",
            )
        )
    elif wear_percent >= 60:
        value = 15.0
        score += value
        factors.append(
            KrtRiskFactor(
                name="wear",
                score=value,
                description=f"Расчётный износ {wear_percent}%: высокий уровень.",
            )
        )
    elif wear_percent >= 45:
        value = 8.0
        score += value
        factors.append(
            KrtRiskFactor(
                name="wear",
                score=value,
                description=f"Расчётный износ {wear_percent}%: умеренно повышенный уровень.",
            )
        )
    else:
        value = 0.0
        factors.append(
            KrtRiskFactor(
                name="wear",
                score=value,
                description=f"Расчётный износ {wear_percent}%: сам по себе не повышает риск КРТ.",
            )
        )

    # 5. Реконструкция.
    if building.reconstruction_year is not None:
        reconstruction_age = current_year - building.reconstruction_year

        if reconstruction_age <= 25:
            value = -15.0
            score += value
            factors.append(
                KrtRiskFactor(
                    name="reconstruction",
                    score=value,
                    description=(
                        f"Реконструкция в {building.reconstruction_year} году: "
                        "снижает оценочный риск КРТ."
                    ),
                )
            )
        else:
            value = -5.0
            score += value
            factors.append(
                KrtRiskFactor(
                    name="reconstruction",
                    score=value,
                    description=(
                        f"Реконструкция в {building.reconstruction_year} году: "
                        "слабо снижает риск, так как была давно."
                    ),
                )
            )

    # 6. Свежие ремонты.
    latest_repair_year = get_latest_repair_year(building)

    if latest_repair_year is None:
        value = 5.0
        score += value
        factors.append(
            KrtRiskFactor(
                name="repair",
                score=value,
                description="Нет данных о ремонтах: риск немного повышен из-за отсутствия подтверждённых обновлений.",
            )
        )
    else:
        repair_age = current_year - latest_repair_year

        if repair_age <= 10:
            value = -8.0
            score += value
            factors.append(
                KrtRiskFactor(
                    name="repair",
                    score=value,
                    description=(
                        f"Последний ремонт в {latest_repair_year} году: "
                        "снижает оценочный риск."
                    ),
                )
            )
        elif repair_age <= 25:
            value = -3.0
            score += value
            factors.append(
                KrtRiskFactor(
                    name="repair",
                    score=value,
                    description=(
                        f"Последний ремонт в {latest_repair_year} году: "
                        "незначительно снижает риск."
                    ),
                )
            )
        else:
            value = 3.0
            score += value
            factors.append(
                KrtRiskFactor(
                    name="repair",
                    score=value,
                    description=(
                        f"Последний ремонт в {latest_repair_year} году: "
                        "ремонт был давно, риск немного повышен."
                    ),
                )
            )

    score = max(0.0, min(100.0, round(score, 2)))

    risk_level, risk_level_description = get_krt_risk_level(score)

    if risk_level == "low":
        conclusion = (
            "По открытым данным объект имеет низкий оценочный риск попадания в КРТ. "
            "Вывод не является юридическим заключением."
        )
    elif risk_level == "medium":
        conclusion = (
            "По открытым данным объект имеет средний оценочный риск КРТ. "
            "Рекомендуется дополнительная проверка градостроительной документации и решений города."
        )
    elif risk_level == "high":
        conclusion = (
            "По открытым данным объект имеет высокий оценочный риск КРТ. "
            "Перед покупкой, ипотечной оценкой или инвестиционным решением требуется дополнительная проверка."
        )
    else:
        conclusion = (
            "По открытым данным объект имеет очень высокий оценочный риск КРТ. "
            "Необходимо проверить официальные документы, адресные программы и градостроительные решения."
        )

    return KrtRiskResponse(
        external_id=building.external_id,
        address=building.address,
        risk_score=score,
        risk_level=risk_level,
        risk_level_description=risk_level_description,
        wear_percent=wear_percent,
        factors=factors,
        warnings=warnings,
        conclusion=conclusion,
    )