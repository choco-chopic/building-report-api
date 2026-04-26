import json

from app.services.spb_api_client import SpbApiClient
from app.services.normalizer import normalize_spb_passport_item


def main() -> None:
    client = SpbApiClient()

    print("Loading first page from SPB API...")

    page = client.fetch_page()

    print(f"Records received: {len(page.results)}")

    if not page.results:
        print("No records found.")
        return

    print("\nNormalizing records...\n")

    for index, raw_item in enumerate(page.results, start=1):
        normalized = normalize_spb_passport_item(raw_item)

        print("=" * 80)
        print(f"Record #{index}")
        print(f"External ID: {normalized.external_id}")
        print(f"Address: {normalized.address}")
        print(f"District: {normalized.district}")
        print(f"Series: {normalized.series}")
        print(f"Build year: {normalized.build_year}")
        print(f"Reconstruction year: {normalized.reconstruction_year}")
        print(f"Storeys: {normalized.storeys_count}")
        print(f"Living area: {normalized.living_area}")
        print(f"Residents: {normalized.residents_count}")
        print(f"Repairs count: {len(normalized.repairs)}")

        if normalized.repairs:
            print("Repairs:")
            for repair in normalized.repairs[:5]:
                print(f"  - {repair.year}: {repair.job}")

            if len(normalized.repairs) > 5:
                print(f"  ... and {len(normalized.repairs) - 5} more")

        print("\nNormalized JSON:")
        print(
            json.dumps(
                normalized.model_dump(),
                ensure_ascii=False,
                indent=2,
                default=str,
            )
        )


if __name__ == "__main__":
    main()