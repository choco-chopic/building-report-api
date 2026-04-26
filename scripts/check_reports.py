from sqlalchemy import func

from app.core.database import SessionLocal
from app.models.report import Report


def main() -> None:
    with SessionLocal() as db:
        reports_count = db.query(func.count(Report.id)).scalar()

        print(f"Reports: {reports_count}")

        latest_report = (
            db.query(Report)
            .order_by(Report.created_at.desc())
            .first()
        )

        if latest_report:
            print()
            print("Latest report:")
            print(f"ID: {latest_report.id}")
            print(f"Building ID: {latest_report.building_id}")
            print(f"External ID: {latest_report.external_id}")
            print(f"Address: {latest_report.address}")
            print(f"Wear: {latest_report.wear_percent}%")
            print(f"Wear level: {latest_report.wear_level}")
            print(f"KRT score: {latest_report.krt_risk_score}")
            print(f"KRT level: {latest_report.krt_risk_level}")
            print(f"Final status: {latest_report.final_status}")
            print(f"Created at: {latest_report.created_at}")


if __name__ == "__main__":
    main()