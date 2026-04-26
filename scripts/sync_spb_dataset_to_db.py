import argparse
import asyncio
import json
import math
import random
from datetime import datetime
from pathlib import Path
from typing import Optional
from urllib.parse import parse_qs, urlencode, urlparse, urlunparse

import httpx

from app.core.database import SessionLocal
from app.models.import_log import ImportLog
from app.repositories.building_repository import BuildingRepository
from app.schemas.spb_passport import SpbApiResponse
from app.services.normalizer import normalize_spb_passport_item
from app.services.spb_api_client import SpbApiClient


DEFAULT_PER_PAGE = 100
DEFAULT_CONCURRENCY = 2
DEFAULT_MAX_RETRIES = 5

FAILED_PAGES_FILE = Path("failed_pages_spb.json")


def normalize_domain(url: str) -> str:
    parsed = urlparse(url)

    if parsed.netloc == "data.gov.spb.ru":
        parsed = parsed._replace(netloc="spb-classif.gate.petersburg.ru")

    return urlunparse(parsed)


def build_page_url(base_url: str, page: int, per_page: int) -> str:
    base_url = normalize_domain(base_url)
    parsed = urlparse(base_url)

    query = parse_qs(parsed.query)
    query["page"] = [str(page)]
    query["per_page"] = [str(per_page)]

    new_query = urlencode(query, doseq=True)

    return urlunparse(parsed._replace(query=new_query))


async def fetch_page_with_retries(
    client: httpx.AsyncClient,
    base_url: str,
    page_number: int,
    per_page: int,
    semaphore: asyncio.Semaphore,
    max_retries: int,
) -> tuple[int, Optional[SpbApiResponse], Optional[str]]:
    url = build_page_url(
        base_url=base_url,
        page=page_number,
        per_page=per_page,
    )

    async with semaphore:
        for attempt in range(1, max_retries + 1):
            try:
                response = await client.get(url)
                response.raise_for_status()

                data = response.json()
                parsed_page = SpbApiResponse.model_validate(data)

                return page_number, parsed_page, None

            except httpx.HTTPStatusError as exc:
                status_code = exc.response.status_code

                if status_code in (429, 500, 502, 503, 504):
                    delay = attempt * 2 + random.uniform(0.5, 2.0)
                    print(
                        f"Page {page_number}: HTTP {status_code}, "
                        f"retry {attempt}/{max_retries}, sleep {delay:.1f}s"
                    )
                    await asyncio.sleep(delay)
                    continue

                return (
                    page_number,
                    None,
                    f"HTTP {status_code}: {exc.response.text[:300]}",
                )

            except httpx.TimeoutException:
                delay = attempt * 2 + random.uniform(0.5, 2.0)
                print(
                    f"Page {page_number}: timeout, "
                    f"retry {attempt}/{max_retries}, sleep {delay:.1f}s"
                )
                await asyncio.sleep(delay)
                continue

            except httpx.RequestError as exc:
                delay = attempt * 2 + random.uniform(0.5, 2.0)
                print(
                    f"Page {page_number}: request error {type(exc).__name__}, "
                    f"retry {attempt}/{max_retries}, sleep {delay:.1f}s"
                )
                await asyncio.sleep(delay)
                continue

            except Exception as exc:
                return page_number, None, f"{type(exc).__name__}: {exc}"

        return page_number, None, f"Failed after {max_retries} retries"


def save_failed_pages(failed_pages: list[dict]) -> None:
    if not failed_pages:
        if FAILED_PAGES_FILE.exists():
            FAILED_PAGES_FILE.unlink()
        return

    with FAILED_PAGES_FILE.open("w", encoding="utf-8") as file:
        json.dump(
            failed_pages,
            file,
            ensure_ascii=False,
            indent=2,
        )


def import_page_to_db(page_number: int, page: SpbApiResponse) -> tuple[int, int]:
    """
    Возвращает:
    imported_count, failed_count
    """
    db = SessionLocal()

    try:
        repository = BuildingRepository(db)

        imported_count = 0
        failed_count = 0

        for raw_item in page.results:
            try:
                normalized = normalize_spb_passport_item(raw_item)

                if normalized.external_id is None:
                    failed_count += 1
                    print(f"Page {page_number}: skipped record without external_id")
                    continue

                repository.upsert_from_normalized(normalized)
                imported_count += 1

            except Exception as exc:
                failed_count += 1
                print(
                    f"Page {page_number}: failed record number={raw_item.number}: {exc}"
                )

        db.commit()

        return imported_count, failed_count

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


async def sync_dataset(
    per_page: int,
    concurrency: int,
    max_retries: int,
    start_page: int | None,
    end_page: int | None,
    max_pages: int | None,
) -> None:
    sync_client = SpbApiClient()
    base_url = sync_client.base_url

    print("Loading first page...")
    first_page = sync_client.fetch_page(
        build_page_url(
            base_url=base_url,
            page=1,
            per_page=per_page,
        )
    )

    total_count = first_page.count or 0
    total_pages = math.ceil(total_count / per_page)

    actual_start_page = start_page or 1
    actual_end_page = end_page or total_pages

    if max_pages is not None:
        actual_end_page = min(actual_end_page, actual_start_page + max_pages - 1)

    if actual_start_page < 1:
        actual_start_page = 1

    if actual_end_page > total_pages:
        actual_end_page = total_pages

    pages_to_process = list(range(actual_start_page, actual_end_page + 1))

    print(f"Total records from API: {total_count}")
    print(f"Per page: {per_page}")
    print(f"Total pages: {total_pages}")
    print(f"Pages to process: {actual_start_page}..{actual_end_page}")
    print(f"Concurrency: {concurrency}")
    print(f"Max retries: {max_retries}")
    print()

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
    db.close()

    timeout = httpx.Timeout(
        connect=30.0,
        read=90.0,
        write=30.0,
        pool=90.0,
    )

    limits = httpx.Limits(
        max_connections=concurrency,
        max_keepalive_connections=concurrency,
    )

    headers = {
        "accept": "application/json",
        "User-Agent": "building-wear-service/0.1",
    }

    semaphore = asyncio.Semaphore(concurrency)

    total_received = 0
    total_imported = 0
    total_failed_records = 0

    processed_pages = 0
    failed_pages: list[dict] = []

    async with httpx.AsyncClient(
        timeout=timeout,
        limits=limits,
        headers=headers,
        follow_redirects=True,
    ) as async_client:
        tasks = [
            fetch_page_with_retries(
                client=async_client,
                base_url=base_url,
                page_number=page_number,
                per_page=per_page,
                semaphore=semaphore,
                max_retries=max_retries,
            )
            for page_number in pages_to_process
        ]

        for task in asyncio.as_completed(tasks):
            page_number, page, error = await task
            processed_pages += 1

            if error is not None or page is None:
                failed_pages.append(
                    {
                        "page": page_number,
                        "error": error or "Unknown error",
                    }
                )
                print(f"Page {page_number}: FAILED: {error}")
                continue

            try:
                imported_count, failed_count = import_page_to_db(
                    page_number=page_number,
                    page=page,
                )

                total_received += len(page.results)
                total_imported += imported_count
                total_failed_records += failed_count

            except Exception as exc:
                failed_pages.append(
                    {
                        "page": page_number,
                        "error": f"DB import error: {type(exc).__name__}: {exc}",
                    }
                )
                print(f"Page {page_number}: DB IMPORT FAILED: {exc}")

            if processed_pages % 10 == 0 or processed_pages == len(pages_to_process):
                print(
                    f"Progress: {processed_pages}/{len(pages_to_process)} pages, "
                    f"received={total_received}, "
                    f"imported={total_imported}, "
                    f"record_errors={total_failed_records}, "
                    f"failed_pages={len(failed_pages)}"
                )

    save_failed_pages(failed_pages)

    db = SessionLocal()

    try:
        import_log = db.query(ImportLog).filter(ImportLog.id == import_log.id).first()

        if import_log is not None:
            import_log.status = "success" if not failed_pages else "partial_success"
            import_log.total_records = total_received
            import_log.imported_records = total_imported
            import_log.failed_records = total_failed_records + len(failed_pages)
            import_log.finished_at = datetime.utcnow()

            if failed_pages:
                import_log.error_message = (
                    f"Failed pages: {len(failed_pages)}. "
                    f"See {FAILED_PAGES_FILE}"
                )

            db.commit()

    finally:
        db.close()

    print()
    print("=" * 80)
    print("SPB DATASET SYNC FINISHED")
    print("=" * 80)
    print(f"Expected total records in API: {total_count}")
    print(f"Pages processed: {processed_pages}/{len(pages_to_process)}")
    print(f"Records received: {total_received}")
    print(f"Records imported or updated: {total_imported}")
    print(f"Record-level errors: {total_failed_records}")
    print(f"Failed pages: {len(failed_pages)}")

    if failed_pages:
        print(f"Failed pages saved to: {FAILED_PAGES_FILE}")

    print("=" * 80)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Sync SPB building passports dataset to PostgreSQL."
    )

    parser.add_argument(
        "--per-page",
        type=int,
        default=DEFAULT_PER_PAGE,
        help="Records per API page.",
    )

    parser.add_argument(
        "--concurrency",
        type=int,
        default=DEFAULT_CONCURRENCY,
        help="Number of concurrent API requests.",
    )

    parser.add_argument(
        "--max-retries",
        type=int,
        default=DEFAULT_MAX_RETRIES,
        help="Maximum retries per page.",
    )

    parser.add_argument(
        "--start-page",
        type=int,
        default=None,
        help="First page to import.",
    )

    parser.add_argument(
        "--end-page",
        type=int,
        default=None,
        help="Last page to import.",
    )

    parser.add_argument(
        "--max-pages",
        type=int,
        default=None,
        help="Maximum number of pages to import from start-page.",
    )

    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()

    asyncio.run(
        sync_dataset(
            per_page=args.per_page,
            concurrency=args.concurrency,
            max_retries=args.max_retries,
            start_page=args.start_page,
            end_page=args.end_page,
            max_pages=args.max_pages,
        )
    )