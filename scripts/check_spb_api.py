import json
from app.services.spb_api_client import SpbApiClient


def main() -> None:
    client = SpbApiClient()

    print("Requesting first page from SPB API...")

    page = client.fetch_page()

    print("API connection: OK")
    print(f"Total count from API: {page.count}")
    print(f"Records on first page: {len(page.results)}")
    print(f"Next page: {page.next}")
    print(f"Previous page: {page.previous}")

    if not page.results:
        print("No records received.")
        return

    first_item = page.results[0]

    print("\nFirst record as parsed Pydantic model:")
    print(first_item.model_dump())

    print("\nFirst record as formatted JSON:")
    print(
        json.dumps(
            first_item.model_dump(),
            ensure_ascii=False,
            indent=2,
            default=str,
        )
    )

    print("\nImportant fields:")
    print(f"Address: {first_item.address}")
    print(f"Street: {first_item.addr_street}")
    print(f"House number: {first_item.addr_number}")
    print(f"District: {first_item.addr_district}")
    print(f"Series: {first_item.data_series}")
    print(f"Build year/date: {first_item.data_buildingdate}")
    print(f"Reconstruction date: {first_item.data_reconstructiondate}")
    print(f"Storeys: {first_item.data_storeys}")
    print(f"Living area: {first_item.data_livingarea}")
    print(f"Residents: {first_item.data_residents}")
    print(f"Repair year: {first_item.repair_year}")
    print(f"Repair job: {first_item.repair_job}")


if __name__ == "__main__":
    main()