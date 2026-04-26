from sqlalchemy.orm import Session

from app.models.building_series import BuildingSeries
from app.services.series_normalizer import normalize_series_name


class BuildingSeriesRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_normalized_name(self, series_name: str | None) -> BuildingSeries | None:
        if not series_name:
            return None

        normalized_name = normalize_series_name(series_name)

        return (
            self.db.query(BuildingSeries)
            .filter(BuildingSeries.normalized_name == normalized_name)
            .first()
        )

    def create_if_not_exists(
        self,
        name: str,
        service_life: int,
        series_coefficient: float,
        construction_type: str | None = None,
        is_panel: bool = False,
        is_typical: bool = False,
        description: str | None = None,
    ) -> BuildingSeries:
        normalized_name = normalize_series_name(name)

        existing = (
            self.db.query(BuildingSeries)
            .filter(BuildingSeries.normalized_name == normalized_name)
            .first()
        )

        if existing:
            return existing

        series = BuildingSeries(
            name=name,
            normalized_name=normalized_name,
            service_life=service_life,
            series_coefficient=series_coefficient,
            construction_type=construction_type,
            is_panel=is_panel,
            is_typical=is_typical,
            description=description,
        )

        self.db.add(series)
        self.db.flush()

        return series