from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import HTMLResponse
from sqlalchemy import or_
from sqlalchemy.orm import Session, selectinload

from app.api.deps import get_db
from app.models.building import Building
from app.repositories.building_series_repository import BuildingSeriesRepository
from app.schemas.building import BuildingListItemResponse, BuildingResponse
from app.schemas.krt import KrtRiskResponse
from app.schemas.summary_report import SummaryReportResponse
from app.schemas.wear import WearCalculationResponse
from app.services.html_report_service import render_summary_report_html
from app.services.krt_risk_service import calculate_krt_risk
from app.services.summary_report_service import build_summary_report
from app.services.wear_calculation_service import calculate_building_wear
from app.models.report import Report
from app.repositories.report_repository import ReportRepository
from app.schemas.report import SavedReportResponse

router = APIRouter(
    prefix="/buildings",
    tags=["Buildings"],
)

def build_report_for_building(
    external_id: int,
    db: Session,
) -> SummaryReportResponse:
    building = get_building_or_404(
        external_id=external_id,
        db=db,
    )

    series_repository = BuildingSeriesRepository(db)
    series_reference = series_repository.get_by_normalized_name(building.series)

    wear_result = calculate_building_wear(
        building=building,
        series_reference=series_reference,
    )

    krt_result = calculate_krt_risk(
        building=building,
        wear_result=wear_result,
        series_reference=series_reference,
    )

    return build_summary_report(
        building=building,
        wear_result=wear_result,
        krt_result=krt_result,
    )

def get_building_or_404(
    external_id: int,
    db: Session,
) -> Building:
    building = (
        db.query(Building)
        .options(selectinload(Building.repairs))
        .filter(Building.external_id == external_id)
        .first()
    )

    if building is None:
        raise HTTPException(
            status_code=404,
            detail=f"Building with external_id={external_id} not found",
        )

    return building

@router.get("", response_model=list[BuildingListItemResponse])
def search_buildings(
    query: str = Query(
        ...,
        min_length=2,
        description="Поисковая строка: адрес, улица, район или серия дома",
    ),
    limit: int = Query(
        20,
        ge=1,
        le=100,
        description="Максимальное количество результатов",
    ),
    db: Session = Depends(get_db),
) -> list[Building]:
    search_pattern = f"%{query.strip()}%"

    buildings = (
        db.query(Building)
        .filter(
            or_(
                Building.address.ilike(search_pattern),
                Building.street.ilike(search_pattern),
                Building.district.ilike(search_pattern),
                Building.series.ilike(search_pattern),
            )
        )
        .order_by(Building.address.asc())
        .limit(limit)
        .all()
    )

    return buildings


@router.get("/{external_id}/wear", response_model=WearCalculationResponse)
def get_building_wear(
    external_id: int,
    db: Session = Depends(get_db),
) -> WearCalculationResponse:
    building = (
        db.query(Building)
        .options(selectinload(Building.repairs))
        .filter(Building.external_id == external_id)
        .first()
    )

    if building is None:
        raise HTTPException(
            status_code=404,
            detail=f"Building with external_id={external_id} not found",
        )

    series_repository = BuildingSeriesRepository(db)
    series_reference = series_repository.get_by_normalized_name(building.series)

    return calculate_building_wear(
        building=building,
        series_reference=series_reference,
    )


@router.get("/{external_id}/krt-risk", response_model=KrtRiskResponse)
def get_building_krt_risk(
    external_id: int,
    db: Session = Depends(get_db),
) -> KrtRiskResponse:
    building = (
        db.query(Building)
        .options(selectinload(Building.repairs))
        .filter(Building.external_id == external_id)
        .first()
    )

    if building is None:
        raise HTTPException(
            status_code=404,
            detail=f"Building with external_id={external_id} not found",
        )

    series_repository = BuildingSeriesRepository(db)
    series_reference = series_repository.get_by_normalized_name(building.series)

    wear_result = calculate_building_wear(
        building=building,
        series_reference=series_reference,
    )

    return calculate_krt_risk(
        building=building,
        wear_result=wear_result,
        series_reference=series_reference,
    )

@router.post("/{external_id}/reports", response_model=SavedReportResponse)
def create_building_report(
    external_id: int,
    db: Session = Depends(get_db),
) -> Report:
    building = get_building_or_404(
        external_id=external_id,
        db=db,
    )

    summary_report = build_report_for_building(
        external_id=external_id,
        db=db,
    )

    report_repository = ReportRepository(db)

    saved_report = report_repository.create_from_summary_report(
        building=building,
        report=summary_report,
    )

    db.commit()
    db.refresh(saved_report)

    return saved_report

@router.get("/{external_id}/summary-report/html", response_class=HTMLResponse)
def get_building_summary_report_html(
    external_id: int,
    db: Session = Depends(get_db),
) -> HTMLResponse:
    report = build_report_for_building(
        external_id=external_id,
        db=db,
    )

    html = render_summary_report_html(report)

    return HTMLResponse(content=html)

@router.get("/{external_id}/summary-report", response_model=SummaryReportResponse)
def get_building_summary_report(
    external_id: int,
    db: Session = Depends(get_db),
) -> SummaryReportResponse:
    return build_report_for_building(
        external_id=external_id,
        db=db,
    )


@router.get("/{external_id}", response_model=BuildingResponse)
def get_building_by_external_id(
    external_id: int,
    db: Session = Depends(get_db),
) -> Building:
    building = (
        db.query(Building)
        .options(selectinload(Building.repairs))
        .filter(Building.external_id == external_id)
        .first()
    )

    if building is None:
        raise HTTPException(
            status_code=404,
            detail=f"Building with external_id={external_id} not found",
        )

    return building