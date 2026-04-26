from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import FileResponse, HTMLResponse
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.models.report import Report
from app.repositories.report_repository import ReportRepository
from app.schemas.report import SavedReportResponse
from app.services.html_report_service import render_saved_summary_report_html
from app.services.pdf_report_service import generate_saved_report_pdf


router = APIRouter(
    prefix="/reports",
    tags=["Reports"],
)


@router.get("/{report_id}", response_model=SavedReportResponse)
def get_saved_report(
    report_id: int,
    db: Session = Depends(get_db),
) -> Report:
    repository = ReportRepository(db)

    report = repository.get_by_id(report_id)

    if report is None:
        raise HTTPException(
            status_code=404,
            detail=f"Report with id={report_id} not found",
        )

    return report


@router.get("/{report_id}/html", response_class=HTMLResponse)
def get_saved_report_html(
    report_id: int,
    db: Session = Depends(get_db),
) -> HTMLResponse:
    repository = ReportRepository(db)

    report = repository.get_by_id(report_id)

    if report is None:
        raise HTTPException(
            status_code=404,
            detail=f"Report with id={report_id} not found",
        )

    html = render_saved_summary_report_html(report.report_data)

    return HTMLResponse(content=html)


@router.get("/{report_id}/pdf")
def get_saved_report_pdf(
    report_id: int,
    db: Session = Depends(get_db),
) -> FileResponse:
    repository = ReportRepository(db)

    report = repository.get_by_id(report_id)

    if report is None:
        raise HTTPException(
            status_code=404,
            detail=f"Report with id={report_id} not found",
        )

    pdf_path = generate_saved_report_pdf(
        report_id=report.id,
        report_data=report.report_data,
    )

    return FileResponse(
        path=pdf_path,
        media_type="application/pdf",
        filename=f"building_report_{report.id}.pdf",
    )


@router.get("", response_model=list[SavedReportResponse])
def list_saved_reports_by_building(
    external_id: int = Query(
        ...,
        description="Внешний ID здания из открытого API Петербурга",
    ),
    limit: int = Query(
        20,
        ge=1,
        le=100,
        description="Максимальное количество отчётов",
    ),
    db: Session = Depends(get_db),
) -> list[Report]:
    repository = ReportRepository(db)

    return repository.list_by_external_id(
        external_id=external_id,
        limit=limit,
    )