from collections import Counter
from typing import Optional

from app.services.spb_api_client import SpbApiClient
from app.services.normalizer import normalize_spb_passport_item


def percent(part: int, total: int) -> float:
    if total == 0:
        return 0.0
    return round(part * 100 / total, 2)


def is_empty(value: object) -> bool:
    return value is None or value == ""


def main() -> None:
    client = SpbApiClient()

    # Для первой проверки можно поставить 10.
    # Для полной проверки всего датасета можно поставить большое число, например 3000.
    max_pages = 10

    print("Checking SPB dataset quality...")
    print(f"Max pages: {max_pages}")
    print()

    total_records = 0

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

    invalid_records = 0

    series_counter: Counter[str] = Counter()
    district_counter: Counter[str] = Counter()
    build_year_counter: Counter[int] = Counter()

    current_url: Optional[str] = client.base_url
    page_number = 1

    while current_url and page_number <= max_pages:
        try:
            page = client.fetch_page(current_url)
        except Exception as exc:
            print(f"ERROR on page {page_number}: {exc}")
            break

        records_on_page = len(page.results)

        print(
            f"Page {page_number}: "
            f"{records_on_page} records, "
            f"total loaded: {total_records + records_on_page}"
        )

        for raw_item in page.results:
            total_records += 1

            try:
                item = normalize_spb_passport_item(raw_item)
            except Exception as exc:
                invalid_records += 1
                print(f"Normalization error on raw number={raw_item.number}: {exc}")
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

        current_url = page.next
        page_number += 1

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
    print("DATASET QUALITY REPORT")
    print("=" * 80)

    print()
    print("General:")
    print(f"Total records checked: {total_records}")
    print(f"Invalid records after normalization: {invalid_records}")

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
    print(
        f"Missing district: {missing_district} "
        f"({percent(missing_district, total_records)}%)"
    )
    print(
        f"Missing series: {missing_series} "
        f"({percent(missing_series, total_records)}%)"
    )
    print(
        f"Missing build year: {missing_build_year} "
        f"({percent(missing_build_year, total_records)}%)"
    )
    print(
        f"Missing storeys: {missing_storeys} "
        f"({percent(missing_storeys, total_records)}%)"
    )
    print(
        f"Missing living area: {missing_living_area} "
        f"({percent(missing_living_area, total_records)}%)"
    )
    print(
        f"Missing residents: {missing_residents} "
        f"({percent(missing_residents, total_records)}%)"
    )
    print(
        f"Missing repair data: {missing_repair_data} "
        f"({percent(missing_repair_data, total_records)}%)"
    )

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

    if missing_number == 0 and len(duplicate_numbers) == 0:
        print("Conclusion: field 'number' can be used as unique external_id.")
    elif len(duplicate_numbers) > 0:
        print("Conclusion: field 'number' is NOT unique. Do not use it as the only unique key.")
    else:
        print("Conclusion: field 'number' has missing values. Use additional key strategy.")

    print("=" * 80)


if __name__ == "__main__":
    main()