from pathlib import Path
from typing import Any

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak,
)


REPORTS_DIR = Path("generated_reports")
FONTS_DIR = Path("app/fonts")


def ensure_reports_dir() -> None:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)


def register_fonts() -> str:
    """
    Для кириллицы нужен TTF-шрифт.
    На Windows обычно есть Arial: C:/Windows/Fonts/arial.ttf.
    """
    candidates = [
        Path("C:/Windows/Fonts/arial.ttf"),
        Path("C:/Windows/Fonts/calibri.ttf"),
        FONTS_DIR / "DejaVuSans.ttf",
    ]

    for font_path in candidates:
        if font_path.exists():
            pdfmetrics.registerFont(TTFont("ProjectFont", str(font_path)))
            return "ProjectFont"

    # Если шрифт не найден, PDF создастся, но кириллица может отображаться некорректно.
    return "Helvetica"


def build_report_pdf_filename(report_id: int) -> str:
    return f"report_{report_id}.pdf"


def value_or_empty(value: Any) -> str:
    if value is None:
        return "Нет данных"
    return str(value)


def make_table(data: list[list[Any]], font_name: str, col_widths: list[float] | None = None) -> Table:
    table = Table(data, colWidths=col_widths)

    table.setStyle(
        TableStyle(
            [
                ("FONTNAME", (0, 0), (-1, -1), font_name),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.black),
                ("GRID", (0, 0), (-1, -1), 0.25, colors.grey),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )

    return table


def p(text: Any, style: ParagraphStyle) -> Paragraph:
    return Paragraph(value_or_empty(text), style)


def generate_saved_report_pdf(
    report_id: int,
    report_data: dict[str, Any],
) -> Path:
    ensure_reports_dir()

    font_name = register_fonts()

    output_path = REPORTS_DIR / build_report_pdf_filename(report_id)

    doc = SimpleDocTemplate(
        str(output_path),
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=16 * mm,
        bottomMargin=16 * mm,
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ProjectTitle",
        parent=styles["Title"],
        fontName=font_name,
        fontSize=18,
        leading=22,
        alignment=TA_LEFT,
        spaceAfter=10,
    )

    h2_style = ParagraphStyle(
        "ProjectHeading2",
        parent=styles["Heading2"],
        fontName=font_name,
        fontSize=13,
        leading=16,
        spaceBefore=12,
        spaceAfter=8,
    )

    normal_style = ParagraphStyle(
        "ProjectNormal",
        parent=styles["Normal"],
        fontName=font_name,
        fontSize=10,
        leading=13,
        spaceAfter=6,
    )

    small_style = ParagraphStyle(
        "ProjectSmall",
        parent=styles["Normal"],
        fontName=font_name,
        fontSize=8,
        leading=10,
        textColor=colors.grey,
    )

    story = []

    building = report_data.get("building", {})
    wear = report_data.get("wear", {})
    wear_calc = wear.get("calculation", {})
    krt = report_data.get("krt_risk", {})

    story.append(p("Отчёт оценочного расчёта по МКД", title_style))
    story.append(
        p(
            "Отчёт сформирован автоматически на основе открытых данных. "
            "Результат является предварительным и не заменяет техническую экспертизу "
            "или юридическое заключение.",
            small_style,
        )
    )
    story.append(Spacer(1, 6))

    story.append(p("1. Общие сведения о здании", h2_style))

    building_table_data = [
        ["Параметр", "Значение"],
        ["Внешний ID", building.get("external_id")],
        ["Адрес", building.get("address")],
        ["Район", building.get("district")],
        ["Серия", building.get("series")],
        ["Год постройки", building.get("build_year")],
        ["Год реконструкции", building.get("reconstruction_year")],
        ["Этажность", building.get("storeys_count")],
        ["Жилая площадь", building.get("living_area")],
        ["Число жителей", building.get("residents_count")],
        ["Управляющая компания", building.get("management_company")],
    ]

    story.append(
        make_table(
            [[p(cell, normal_style) for cell in row] for row in building_table_data],
            font_name=font_name,
            col_widths=[55 * mm, 115 * mm],
        )
    )

    story.append(p("2. Итоговая оценка", h2_style))

    final_table_data = [
        ["Параметр", "Значение"],
        ["Итоговый статус", report_data.get("final_status")],
        ["Описание статуса", report_data.get("final_status_description")],
        ["Заключение", report_data.get("conclusion")],
    ]

    story.append(
        make_table(
            [[p(cell, normal_style) for cell in row] for row in final_table_data],
            font_name=font_name,
            col_widths=[55 * mm, 115 * mm],
        )
    )

    story.append(p("3. Физический износ", h2_style))

    wear_table_data = [
        ["Параметр", "Значение"],
        ["Расчётный износ", f"{wear.get('wear_percent')}%"],
        ["Уровень износа", wear.get("wear_level_description")],
        ["Текущий год", wear_calc.get("current_year")],
        ["Год постройки", wear_calc.get("build_year")],
        ["Срок службы серии", wear_calc.get("service_life")],
        ["Износ по возрасту", wear_calc.get("age_wear")],
        ["Поправка по серии", wear_calc.get("series_coefficient")],
        ["Поправка по этажности", wear_calc.get("storeys_coefficient")],
        ["Поправка по плотности", wear_calc.get("density_coefficient")],
        ["Поправка по инженерным системам", wear_calc.get("engineering_coefficient")],
        ["Снижение за счёт ремонтов", wear_calc.get("repair_reduction")],
        ["Снижение за счёт реконструкции", wear_calc.get("reconstruction_reduction")],
        ["Сырая оценка износа", wear_calc.get("raw_wear")],
    ]

    story.append(
        make_table(
            [[p(cell, normal_style) for cell in row] for row in wear_table_data],
            font_name=font_name,
            col_widths=[70 * mm, 100 * mm],
        )
    )

    story.append(PageBreak())

    story.append(p("4. Оценка риска КРТ", h2_style))

    krt_table_data = [
        ["Параметр", "Значение"],
        ["Балл риска КРТ", krt.get("risk_score")],
        ["Уровень риска КРТ", krt.get("risk_level_description")],
        ["Износ, использованный в оценке", f"{krt.get('wear_percent')}%"],
        ["Вывод по КРТ", krt.get("conclusion")],
    ]

    story.append(
        make_table(
            [[p(cell, normal_style) for cell in row] for row in krt_table_data],
            font_name=font_name,
            col_widths=[60 * mm, 110 * mm],
        )
    )

    story.append(p("5. Факторы риска КРТ", h2_style))

    factors = krt.get("factors", [])

    if factors:
        factor_rows = [["Фактор", "Балл", "Описание"]]

        for factor in factors:
            factor_rows.append(
                [
                    factor.get("name"),
                    factor.get("score"),
                    factor.get("description"),
                ]
            )

        story.append(
            make_table(
                [[p(cell, normal_style) for cell in row] for row in factor_rows],
                font_name=font_name,
                col_widths=[35 * mm, 25 * mm, 110 * mm],
            )
        )
    else:
        story.append(p("Факторы риска КРТ не сформированы.", normal_style))

    story.append(p("6. Рекомендации", h2_style))

    recommendations = report_data.get("recommendations", [])

    if recommendations:
        for item in recommendations:
            story.append(p(f"• {item}", normal_style))
    else:
        story.append(p("Рекомендации не сформированы.", normal_style))

    story.append(p("7. Предупреждения о качестве данных", h2_style))

    warnings = report_data.get("warnings", [])

    if warnings:
        for item in warnings:
            story.append(p(f"• {item}", normal_style))
    else:
        story.append(p("Критичных предупреждений по полноте данных не сформировано.", normal_style))

    story.append(Spacer(1, 12))
    story.append(
        p(
            "Расчёт выполнен автоматически. Для принятия юридически или финансово "
            "значимых решений требуется проверка официальных документов, технической "
            "документации и градостроительных решений.",
            small_style,
        )
    )

    doc.build(story)

    return output_path