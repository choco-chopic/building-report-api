from sqlalchemy.orm import Session

from app.models.building import Building
from app.models.building_repair import BuildingRepair
from app.schemas.normalized_building import NormalizedBuilding


class BuildingRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_external_id(self, external_id: int) -> Building | None:
        return (
            self.db.query(Building)
            .filter(Building.external_id == external_id)
            .first()
        )

    def upsert_from_normalized(self, item: NormalizedBuilding) -> Building:
        """
        Если здание уже есть — обновляем.
        Если здания нет — создаём.
        Ремонты перезаписываем полностью, потому что API отдаёт их как актуальный список.
        """

        building = self.get_by_external_id(item.external_id)

        if building is None:
            building = Building(external_id=item.external_id)
            self.db.add(building)

        building.address = item.address
        building.district = item.district

        building.street = item.street
        building.house_number = item.house_number
        building.building = item.building
        building.letter = item.letter

        building.series = item.series

        building.build_year = item.build_year
        building.reconstruction_year = item.reconstruction_year

        building.building_area = item.building_area
        building.living_area = item.living_area
        building.non_living_area = item.non_living_area
        building.mansard_area = item.mansard_area
        building.basement_area = item.basement_area

        building.stairs_count = item.stairs_count
        building.storeys_count = item.storeys_count
        building.residents_count = item.residents_count

        building.lift_count = item.lift_count
        building.lift_repair_year = item.lift_repair_year
        building.lift_reconstruction_year = item.lift_reconstruction_year

        building.roof_metal_area = item.roof_metal_area

        building.management_company = item.management_company
        building.failure_flag = item.failure_flag

        building.heating_central = item.engineering.heating_central
        building.heating_auto = item.engineering.heating_auto
        building.heating_fire = item.engineering.heating_fire

        building.hot_water = item.engineering.hot_water
        building.hot_water_gas = item.engineering.hot_water_gas
        building.hot_water_wood = item.engineering.hot_water_wood

        building.electro = item.engineering.electro

        building.gas_central = item.engineering.gas_central
        building.gas_noncentral = item.engineering.gas_noncentral

        building.refuse_chute = item.engineering.refuse_chute

        building.raw_number = item.raw_number

        self.db.flush()

        self.db.query(BuildingRepair).filter(
            BuildingRepair.building_id == building.id
        ).delete()

        for repair in item.repairs:
            db_repair = BuildingRepair(
                building_id=building.id,
                year=repair.year,
                job=repair.job,
            )
            self.db.add(db_repair)

        return building