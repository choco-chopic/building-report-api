from pathlib import Path
from typing import Any

from jinja2 import Environment, FileSystemLoader, select_autoescape

from app.schemas.summary_report import SummaryReportResponse


BASE_DIR = Path(__file__).resolve().parent.parent
TEMPLATES_DIR = BASE_DIR / "templates"


env = Environment(
    loader=FileSystemLoader(TEMPLATES_DIR),
    autoescape=select_autoescape(["html", "xml"]),
)


def render_summary_report_html(report: SummaryReportResponse) -> str:
    template = env.get_template("summary_report.html")

    return template.render(
        report=report,
    )


def render_saved_summary_report_html(report_data: dict[str, Any]) -> str:
    template = env.get_template("summary_report.html")

    return template.render(
        report=report_data,
    )