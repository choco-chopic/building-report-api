from sqlalchemy.orm import Session

from app.models.building import Building
from app.models.report import Report
from app.schemas.summary_report import SummaryReportResponse


class ReportRepository:
    def __init__(self, db: Session):
        self.db = db

    def create_from_summary_report(
        self,
        building: Building,
        report: SummaryReportResponse,
    ) -> Report:
        db_report = Report(
            building_id=building.id,
            external_id=building.external_id,
            address=building.address,
            wear_percent=report.wear.wear_percent,
            wear_level=report.wear.wear_level,
            krt_risk_score=report.krt_risk.risk_score,
            krt_risk_level=report.krt_risk.risk_level,
            final_status=report.final_status,
            report_data=report.model_dump(mode="json"),
        )

        self.db.add(db_report)
        self.db.flush()

        return db_report

    def get_by_id(self, report_id: int) -> Report | None:
        return (
            self.db.query(Report)
            .filter(Report.id == report_id)
            .first()
        )

    def list_by_external_id(
        self,
        external_id: int,
        limit: int = 20,
    ) -> list[Report]:
        return (
            self.db.query(Report)
            .filter(Report.external_id == external_id)
            .order_by(Report.created_at.desc())
            .limit(limit)
            .all()
        )