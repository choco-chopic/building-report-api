import asyncio
import math
from collections import Counter
from typing import Optional
from urllib.parse import urlparse, parse_qs, urlencode, urlunparse

import httpx

import random

from app.schemas.spb_passport import SpbApiResponse
from app.services.normalizer import normalize_spb_passport_item
from app.services.spb_api_client import SpbApiClient


CONCURRENCY = 2
PAGE_SIZE = 100
MAX_RETRIES = 5


def percent(part: int, total: int) -> float:
    if total == 0:
        return 0.0
    return round(part * 100 / total, 2)


def is_empty(value: object) -> bool:
    return value is None or value == ""


def normalize_domain(url: str) -> str:
    parsed = urlparse(url)

    if parsed.netloc == "data.gov.spb.ru":
        parsed = parsed._replace(netloc="spb-classif.gate.petersburg.ru")

    return urlunparse(parsed)


def build_page_url(base_url: str, page: int) -> str:
    base_url = normalize_domain(base_url)
    parsed = urlparse(base_url)

    query = parse_qs(parsed.query)
    query["page"] = [str(page)]
    query["per_page"] = [str(PAGE_SIZE)]

    new_query = urlencode(query, doseq=True)

    return urlunparse(parsed._replace(query=new_query))


async def fetch_page(
    client: httpx.AsyncClient,
    base_url: str,
    page_number: int,
    semaphore: asyncio.Semaphore,
) -> tuple[int, Optional[SpbApiResponse], Optional[str]]:
    url = build_page_url(base_url, page_number)

    async with semaphore:
        for attempt in range(1, MAX_RETRIES + 1):
            try:
                response = await client.get(url)
                response.raise_for_status()

                data = response.json()
                parsed_page = SpbApiResponse.model_validate(data)

                return page_number, parsed_page, None

            except httpx.HTTPStatusError as exc:
                status_code = exc.response.status_code

                if status_code in (429, 500, 502, 503, 504):
                    delay = attempt * 2 + random.uniform(0, 1.5)
                    print(
                        f"Page {page_number}: HTTP {status_code}, "
                        f"retry {attempt}/{MAX_RETRIES}, sleep {delay:.1f}s"
                    )
                    await asyncio.sleep(delay)
                    continue

                return page_number, None, (
                    f"HTTP {status_code}: {exc.response.text[:300]}"
                )

            except httpx.TimeoutException:
                delay = attempt * 2 + random.uniform(0, 1.5)
                print(
                    f"Page {page_number}: timeout, "
                    f"retry {attempt}/{MAX_RETRIES}, sleep {delay:.1f}s"
                )
                await asyncio.sleep(delay)
                continue

            except httpx.RequestError as exc:
                delay = attempt * 2 + random.uniform(0, 1.5)
                print(
                    f"Page {page_number}: request error {type(exc).__name__}, "
                    f"retry {attempt}/{MAX_RETRIES}, sleep {delay:.1f}s"
                )
                await asyncio.sleep(delay)
                continue

            except Exception as exc:
                return page_number, None, f"{type(exc).__name__}: {exc}"

        return page_number, None, f"Failed after {MAX_RETRIES} retries"


async def main() -> None:
    sync_client = SpbApiClient()
    base_url = sync_client.base_url

    print("Loading first page...")
    first_page = sync_client.fetch_page(base_url)

    total_count = first_page.count or 0
    total_pages = math.ceil(total_count / PAGE_SIZE)

    print(f"Total records: {total_count}")
    print(f"Estimated pages: {total_pages}")
    print(f"Concurrency: {CONCURRENCY}")
    print()

    semaphore = asyncio.Semaphore(CONCURRENCY)

    timeout = httpx.Timeout(
        connect=30.0,
        read=90.0,
        write=30.0,
        pool=90.0,
    )

    headers = {
        "accept": "application/json",
        "User-Agent": "building-wear-service/0.1",
    }

    total_records = 0
    invalid_records = 0
    errors: list[tuple[int, str]] = []

    numbers: list[int] = []
    addresses: list[str] = []

    missing_number = 0
    missing_address = 0
    missing_district = 0
    missing_series = 0
    missing_build_year = 0
    missing_storeys = 0
    missing_living_area = 0
    missing_residents = 0
    missing_repair_data = 0

    series_counter: Counter[str] = Counter()
    district_counter: Counter[str] = Counter()
    build_year_counter: Counter[int] = Counter()

    limits = httpx.Limits(
        max_connections=CONCURRENCY,
        max_keepalive_connections=CONCURRENCY,
    )

    async with httpx.AsyncClient(
        timeout=timeout,
        headers=headers,
        follow_redirects=True,
        limits=limits,
    ) as async_client:
        tasks = [
            fetch_page(
                client=async_client,
                base_url=base_url,
                page_number=page_number,
                semaphore=semaphore,
            )
            for page_number in range(1, total_pages + 1)
        ]

        processed_pages = 0

        for task in asyncio.as_completed(tasks):
            page_number, page, error = await task
            processed_pages += 1

            if error is not None:
                errors.append((page_number, error))
                print(f"Page {page_number}: ERROR: {error}")
                continue

            if page is None:
                errors.append((page_number, "Unknown error"))
                print(f"Page {page_number}: UNKNOWN ERROR")
                continue

            for raw_item in page.results:
                total_records += 1

                try:
                    item = normalize_spb_passport_item(raw_item)
                except Exception as exc:
                    invalid_records += 1
                    print(f"Normalization error on page {page_number}: {exc}")
                    continue

                if item.external_id is None:
                    missing_number += 1
                else:
                    numbers.append(item.external_id)

                if is_empty(item.address):
                    missing_address += 1
                else:
                    addresses.append(item.address)

                if is_empty(item.district):
                    missing_district += 1
                else:
                    district_counter[item.district] += 1

                if is_empty(item.series):
                    missing_series += 1
                else:
                    series_counter[item.series] += 1

                if item.build_year is None:
                    missing_build_year += 1
                else:
                    build_year_counter[item.build_year] += 1

                if item.storeys_count is None:
                    missing_storeys += 1

                if item.living_area is None:
                    missing_living_area += 1

                if item.residents_count is None:
                    missing_residents += 1

                if not item.repairs:
                    missing_repair_data += 1

            if processed_pages % 50 == 0 or processed_pages == total_pages:
                print(
                    f"Processed pages: {processed_pages}/{total_pages}, "
                    f"records: {total_records}, "
                    f"errors: {len(errors)}"
                )

    unique_numbers = set(numbers)
    duplicate_numbers = [
        number for number, count in Counter(numbers).items() if count > 1
    ]

    unique_addresses = set(addresses)
    duplicate_addresses = [
        address for address, count in Counter(addresses).items() if count > 1
    ]

    print()
    print("=" * 80)
    print("FAST DATASET QUALITY REPORT")
    print("=" * 80)

    print()
    print("General:")
    print(f"Expected records from API count: {total_count}")
    print(f"Total records checked: {total_records}")
    print(f"Pages expected: {total_pages}")
    print(f"Pages with errors: {len(errors)}")
    print(f"Invalid records after normalization: {invalid_records}")

    if errors:
        print()
        print("First errors:")
        for page_number, error in errors[:20]:
            print(f"  Page {page_number}: {error}")

    print()
    print("External ID / number:")
    print(f"Records with number: {len(numbers)}")
    print(f"Records without number: {missing_number}")
    print(f"Unique numbers: {len(unique_numbers)}")
    print(f"Duplicate numbers count: {len(duplicate_numbers)}")

    if duplicate_numbers:
        print("First duplicate numbers:")
        for number in duplicate_numbers[:20]:
            print(f"  - {number}")

    print()
    print("Address:")
    print(f"Records with address: {len(addresses)}")
    print(f"Records without address: {missing_address}")
    print(f"Unique addresses: {len(unique_addresses)}")
    print(f"Duplicate addresses count: {len(duplicate_addresses)}")

    if duplicate_addresses:
        print("First duplicate addresses:")
        for address in duplicate_addresses[:20]:
            print(f"  - {address}")

    print()
    print("Missing key fields:")
    print(f"Missing district: {missing_district} ({percent(missing_district, total_records)}%)")
    print(f"Missing series: {missing_series} ({percent(missing_series, total_records)}%)")
    print(f"Missing build year: {missing_build_year} ({percent(missing_build_year, total_records)}%)")
    print(f"Missing storeys: {missing_storeys} ({percent(missing_storeys, total_records)}%)")
    print(f"Missing living area: {missing_living_area} ({percent(missing_living_area, total_records)}%)")
    print(f"Missing residents: {missing_residents} ({percent(missing_residents, total_records)}%)")
    print(f"Missing repair data: {missing_repair_data} ({percent(missing_repair_data, total_records)}%)")

    print()
    print("Top 20 districts:")
    for district, count in district_counter.most_common(20):
        print(f"  {district}: {count}")

    print()
    print("Top 30 building series:")
    for series, count in series_counter.most_common(30):
        print(f"  {series}: {count}")

    print()
    print("Build year range:")
    if build_year_counter:
        years = sorted(build_year_counter.keys())
        print(f"Min build year: {years[0]}")
        print(f"Max build year: {years[-1]}")
    else:
        print("No build years found.")

    print()
    print("Top 20 build years:")
    for year, count in build_year_counter.most_common(20):
        print(f"  {year}: {count}")

    print()
    print("=" * 80)

    if errors:
        print("Conclusion: dataset was checked partially because some pages failed.")
    elif missing_number == 0 and len(duplicate_numbers) == 0:
        print("Conclusion: field 'number' can be used as unique external_id.")
    elif len(duplicate_numbers) > 0:
        print("Conclusion: field 'number' is NOT unique. Do not use it as the only unique key.")
    else:
        print("Conclusion: field 'number' has missing values. Use additional key strategy.")

    print("=" * 80)


if __name__ == "__main__":
    asyncio.run(main())