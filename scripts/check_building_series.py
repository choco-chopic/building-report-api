from app.core.database import SessionLocal
from app.models.building_series import BuildingSeries


def main() -> None:
    with SessionLocal() as db:
        count = db.query(BuildingSeries).count()

        print(f"Building series count: {count}")

        rows = (
            db.query(BuildingSeries)
            .order_by(BuildingSeries.name.asc())
            .limit(30)
            .all()
        )

        for row in rows:
            print(
                f"{row.id}: {row.name} | "
                f"normalized={row.normalized_name} | "
                f"life={row.service_life} | "
                f"k={row.series_coefficient} | "
                f"type={row.construction_type}"
            )


if __name__ == "__main__":
    main()