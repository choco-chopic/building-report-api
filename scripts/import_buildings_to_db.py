from datetime import datetime
from typing import Optional

from app.core.database import SessionLocal
from app.models.import_log import ImportLog
from app.repositories.building_repository import BuildingRepository
from app.services.normalizer import normalize_spb_passport_item
from app.services.spb_api_client import SpbApiClient


def import_buildings(max_pages: int = 5) -> None:
    client = SpbApiClient()

    db = SessionLocal()

    import_log = ImportLog(
        source="spb_open_api",
        status="running",
        total_records=0,
        imported_records=0,
        failed_records=0,
        started_at=datetime.utcnow(),
    )

    db.add(import_log)
    db.commit()
    db.refresh(import_log)

    repository = BuildingRepository(db)

    current_url: Optional[str] = client.base_url
    page_number = 1

    total_records = 0
    imported_records = 0
    failed_records = 0

    try:
        while current_url and page_number <= max_pages:
            print(f"Loading page {page_number}: {current_url}")

            page = client.fetch_page(current_url)

            print(f"Records on page: {len(page.results)}")

            for raw_item in page.results:
                total_records += 1

                try:
                    normalized = normalize_spb_passport_item(raw_item)

                    if normalized.external_id is None:
                        failed_records += 1
                        print("Skipped record without external_id")
                        continue

                    repository.upsert_from_normalized(normalized)
                    imported_records += 1

                except Exception as exc:
                    failed_records += 1
                    print(f"Failed to import record number={raw_item.number}: {exc}")

            db.commit()

            print(
                f"Page {page_number} committed. "
                f"Imported: {imported_records}, failed: {failed_records}"
            )

            current_url = page.next
            page_number += 1

        import_log.status = "success"
        import_log.total_records = total_records
        import_log.imported_records = imported_records
        import_log.failed_records = failed_records
        import_log.finished_at = datetime.utcnow()

        db.commit()

    except Exception as exc:
        db.rollback()

        import_log.status = "failed"
        import_log.total_records = total_records
        import_log.imported_records = imported_records
        import_log.failed_records = failed_records
        import_log.error_message = str(exc)
        import_log.finished_at = datetime.utcnow()

        db.add(import_log)
        db.commit()

        raise

    finally:
        db.close()

    print()
    print("=" * 80)
    print("IMPORT FINISHED")
    print("=" * 80)
    print(f"Total records: {total_records}")
    print(f"Imported records: {imported_records}")
    print(f"Failed records: {failed_records}")
    print("=" * 80)


if __name__ == "__main__":
    # Сначала импортируем только несколько страниц.
    # Если SPB_API_URL содержит ?per_page=100, то max_pages=5 даст около 500 записей.
    import_buildings(max_pages=5)