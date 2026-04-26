from sqlalchemy import text

from app.core.database import SessionLocal


def main() -> None:
    with SessionLocal() as db:
        result = db.execute(text("SELECT 1"))
        print(f"Database connection OK: {result.scalar()}")


if __name__ == "__main__":
    main()