from sqlalchemy import func

from app.core.database import SessionLocal
from app.models.building import Building
from app.models.building_repair import BuildingRepair
from app.models.import_log import ImportLog


def main() -> None:
    with SessionLocal() as db:
        buildings_count = db.query(func.count(Building.id)).scalar()
        repairs_count = db.query(func.count(BuildingRepair.id)).scalar()
        logs_count = db.query(func.count(ImportLog.id)).scalar()

        print("Database data:")
        print(f"Buildings: {buildings_count}")
        print(f"Repairs: {repairs_count}")
        print(f"Import logs: {logs_count}")

        first_building = db.query(Building).order_by(Building.id.asc()).first()

        if first_building:
            print()
            print("First building:")
            print(f"ID: {first_building.id}")
            print(f"External ID: {first_building.external_id}")
            print(f"Address: {first_building.address}")
            print(f"District: {first_building.district}")
            print(f"Series: {first_building.series}")
            print(f"Build year: {first_building.build_year}")
            print(f"Storeys: {first_building.storeys_count}")
            print(f"Living area: {first_building.living_area}")
            print(f"Residents: {first_building.residents_count}")
            print(f"Repairs: {len(first_building.repairs)}")


if __name__ == "__main__":
    main()