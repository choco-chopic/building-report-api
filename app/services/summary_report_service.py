from app.models.building import Building
from app.schemas.krt import KrtRiskResponse
from app.schemas.summary_report import SummaryBuildingInfo, SummaryReportResponse
from app.schemas.wear import WearCalculationResponse


def get_final_status(
    wear_percent: float,
    krt_score: float,
) -> tuple[str, str]:
    if wear_percent >= 80 or krt_score >= 80:
        return (
            "critical",
            "Критический уровень риска: требуется обязательная дополнительная проверка объекта.",
        )

    if wear_percent >= 60 or krt_score >= 60:
        return (
            "high_risk",
            "Высокий уровень риска: объект требует внимательной проверки перед принятием решения.",
        )

    if wear_percent >= 45 or krt_score >= 30:
        return (
            "moderate_risk",
            "Умеренный уровень риска: объект имеет отдельные значимые факторы риска.",
        )

    return (
        "low_risk",
        "Низкий уровень риска по доступным открытым данным.",
    )


def build_recommendations(
    building: Building,
    wear_result: WearCalculationResponse,
    krt_result: KrtRiskResponse,
) -> list[str]:
    recommendations: list[str] = []

    if wear_result.wear_percent >= 80:
        recommendations.append(
            "Провести дополнительную техническую проверку здания: расчётный износ находится на критическом уровне."
        )
    elif wear_result.wear_percent >= 60:
        recommendations.append(
            "Проверить техническое состояние конструкций и инженерных систем: расчётный износ высокий."
        )

    if krt_result.risk_score >= 60:
        recommendations.append(
            "Проверить градостроительную документацию, адресные программы и официальные решения по КРТ."
        )
    elif krt_result.risk_score >= 30:
        recommendations.append(
            "Дополнительно проверить район и квартал на наличие признаков комплексного развития территории."
        )

    if building.build_year is None:
        recommendations.append(
            "Уточнить год постройки здания, так как без него расчёт износа менее надёжен."
        )

    if not building.series:
        recommendations.append(
            "Уточнить серию или конструктивный тип здания, так как этот параметр влияет на расчёт срока службы и риска КРТ."
        )

    if building.living_area is None or building.residents_count is None:
        recommendations.append(
            "Уточнить жилую площадь и число жителей для корректной оценки плотности проживания."
        )

    if not building.repairs:
        recommendations.append(
            "Проверить сведения о капитальном ремонте: в паспорте здания отсутствуют данные о ремонтах."
        )

    if building.reconstruction_year is None:
        recommendations.append(
            "Проверить, проводилась ли реконструкция здания, так как этот фактор может снижать оценочный риск."
        )

    if not recommendations:
        recommendations.append(
            "Критичных факторов по открытым данным не выявлено. Рекомендуется стандартная проверка документов перед принятием решения."
        )

    return recommendations


def build_conclusion(
    building: Building,
    wear_result: WearCalculationResponse,
    krt_result: KrtRiskResponse,
    final_status: str,
) -> str:
    address = building.address or f"external_id={building.external_id}"

    if final_status == "critical":
        return (
            f"По объекту {address} выявлен критический уровень оценочного риска. "
            f"Расчётный физический износ составляет {wear_result.wear_percent}%, "
            f"оценочный риск КРТ — {krt_result.risk_score} баллов. "
            "Перед покупкой, ипотечной оценкой или инвестиционным решением требуется углублённая проверка."
        )

    if final_status == "high_risk":
        return (
            f"По объекту {address} выявлен высокий уровень оценочного риска. "
            f"Расчётный физический износ составляет {wear_result.wear_percent}%, "
            f"оценочный риск КРТ — {krt_result.risk_score} баллов. "
            "Объект не следует оценивать только по рыночной цене без проверки технического состояния и градостроительного контекста."
        )

    if final_status == "moderate_risk":
        return (
            f"По объекту {address} выявлен умеренный уровень риска. "
            f"Расчётный физический износ составляет {wear_result.wear_percent}%, "
            f"оценочный риск КРТ — {krt_result.risk_score} баллов. "
            "Рекомендуется дополнительная проверка отдельных факторов риска."
        )

    return (
        f"По объекту {address} по доступным открытым данным выявлен низкий уровень риска. "
        f"Расчётный физический износ составляет {wear_result.wear_percent}%, "
        f"оценочный риск КРТ — {krt_result.risk_score} баллов. "
        "Вывод является предварительным и не заменяет техническую экспертизу."
    )


def build_summary_report(
    building: Building,
    wear_result: WearCalculationResponse,
    krt_result: KrtRiskResponse,
) -> SummaryReportResponse:
    final_status, final_status_description = get_final_status(
        wear_percent=wear_result.wear_percent,
        krt_score=krt_result.risk_score,
    )

    recommendations = build_recommendations(
        building=building,
        wear_result=wear_result,
        krt_result=krt_result,
    )

    conclusion = build_conclusion(
        building=building,
        wear_result=wear_result,
        krt_result=krt_result,
        final_status=final_status,
    )

    warnings = []

    warnings.extend(wear_result.warnings)
    warnings.extend(krt_result.warnings)

    # Убираем дубли, сохраняя порядок.
    warnings = list(dict.fromkeys(warnings))

    return SummaryReportResponse(
        building=SummaryBuildingInfo(
            external_id=building.external_id,
            address=building.address,
            district=building.district,
            series=building.series,
            build_year=building.build_year,
            reconstruction_year=building.reconstruction_year,
            storeys_count=building.storeys_count,
            living_area=building.living_area,
            residents_count=building.residents_count,
            management_company=building.management_company,
        ),
        wear=wear_result,
        krt_risk=krt_result,
        final_status=final_status,
        final_status_description=final_status_description,
        conclusion=conclusion,
        recommendations=recommendations,
        warnings=warnings,
    )