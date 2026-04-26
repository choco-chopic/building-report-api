from app.core.database import SessionLocal
from app.repositories.building_series_repository import BuildingSeriesRepository


SERIES_DATA = [
    {
        "name": "Индивидуальный",
        "service_life": 125,
        "series_coefficient": 0.0,
        "construction_type": "индивидуальный проект",
        "is_panel": False,
        "is_typical": False,
        "description": "Индивидуальный проект. Используется как базовый вариант без дополнительной штрафной поправки.",
    },
    {
        "name": "индивидуальный",
        "service_life": 125,
        "series_coefficient": 0.0,
        "construction_type": "индивидуальный проект",
        "is_panel": False,
        "is_typical": False,
        "description": "Нижний регистр варианта 'Индивидуальный'.",
    },
    {
        "name": "Инд",
        "service_life": 125,
        "series_coefficient": 0.0,
        "construction_type": "индивидуальный проект",
        "is_panel": False,
        "is_typical": False,
        "description": "Сокращённое обозначение индивидуального проекта.",
    },
    {
        "name": "инд",
        "service_life": 125,
        "series_coefficient": 0.0,
        "construction_type": "индивидуальный проект",
        "is_panel": False,
        "is_typical": False,
        "description": "Сокращённое обозначение индивидуального проекта.",
    },
    {
        "name": "Индивидуальный проект",
        "service_life": 125,
        "series_coefficient": 0.0,
        "construction_type": "индивидуальный проект",
        "is_panel": False,
        "is_typical": False,
        "description": "Индивидуальный проект.",
    },
    {
        "name": "137",
        "service_life": 125,
        "series_coefficient": 1.0,
        "construction_type": "панельный",
        "is_panel": True,
        "is_typical": True,
        "description": "Типовая серия. Для MVP задана умеренная поправка.",
    },
    {
        "name": "1-335",
        "service_life": 100,
        "series_coefficient": 8.0,
        "construction_type": "панельный",
        "is_panel": True,
        "is_typical": True,
        "description": "Массовая панельная серия хрущёвского периода.",
    },
    {
        "name": "1-335-30",
        "service_life": 100,
        "series_coefficient": 8.0,
        "construction_type": "панельный",
        "is_panel": True,
        "is_typical": True,
        "description": "Вариант серии 1-335.",
    },
    {
        "name": "1-507",
        "service_life": 100,
        "series_coefficient": 6.0,
        "construction_type": "панельный",
        "is_panel": True,
        "is_typical": True,
        "description": "Массовая типовая серия.",
    },
    {
        "name": "1-ЛГ-507-7",
        "service_life": 100,
        "series_coefficient": 6.0,
        "construction_type": "панельный",
        "is_panel": True,
        "is_typical": True,
        "description": "Вариант серии 507.",
    },
    {
        "name": "1ЛГ-504Д",
        "service_life": 100,
        "series_coefficient": 5.0,
        "construction_type": "панельный",
        "is_panel": True,
        "is_typical": True,
        "description": "Типовая панельная серия.",
    },
    {
        "name": "504",
        "service_life": 100,
        "series_coefficient": 5.0,
        "construction_type": "панельный",
        "is_panel": True,
        "is_typical": True,
        "description": "Сокращённое обозначение серии 504.",
    },
    {
        "name": "600.11",
        "service_life": 100,
        "series_coefficient": 4.0,
        "construction_type": "панельный",
        "is_panel": True,
        "is_typical": True,
        "description": "Типовая серия.",
    },
    {
        "name": "1ЛГ-600",
        "service_life": 100,
        "series_coefficient": 4.0,
        "construction_type": "панельный",
        "is_panel": True,
        "is_typical": True,
        "description": "Вариант серии 600.",
    },
    {
        "name": "1-528 КП",
        "service_life": 150,
        "series_coefficient": -2.0,
        "construction_type": "кирпичный",
        "is_panel": False,
        "is_typical": True,
        "description": "Кирпичная серия. В MVP получает понижающую поправку.",
    },
    {
        "name": "1-528КП",
        "service_life": 150,
        "series_coefficient": -2.0,
        "construction_type": "кирпичный",
        "is_panel": False,
        "is_typical": True,
        "description": "Кирпичная серия.",
    },
    {
        "name": "1-528-КП",
        "service_life": 150,
        "series_coefficient": -2.0,
        "construction_type": "кирпичный",
        "is_panel": False,
        "is_typical": True,
        "description": "Кирпичная серия.",
    },
    {
        "name": "1-528КНП",
        "service_life": 150,
        "series_coefficient": -2.0,
        "construction_type": "кирпичный",
        "is_panel": False,
        "is_typical": True,
        "description": "Кирпичная серия.",
    },
    {
        "name": "1-528",
        "service_life": 150,
        "series_coefficient": -2.0,
        "construction_type": "кирпичный",
        "is_panel": False,
        "is_typical": True,
        "description": "Кирпичная серия.",
    },
]


def main() -> None:
    with SessionLocal() as db:
        repository = BuildingSeriesRepository(db)

        created_or_existing = 0

        for item in SERIES_DATA:
            repository.create_if_not_exists(**item)
            created_or_existing += 1

        db.commit()

        print(f"Building series seeded: {created_or_existing}")


if __name__ == "__main__":
    main()