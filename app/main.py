from fastapi import FastAPI

from app.api.v1.buildings import router as buildings_router
from app.api.v1.reports import router as reports_router


app = FastAPI(
    title="Building Wear Service",
    description=(
        "API для хранения данных МКД Санкт-Петербурга, "
        "расчёта физического износа и формирования отчётов."
    ),
    version="0.1.0",
)


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


app.include_router(
    buildings_router,
    prefix="/api/v1",
)

app.include_router(
    reports_router,
    prefix="/api/v1",
)