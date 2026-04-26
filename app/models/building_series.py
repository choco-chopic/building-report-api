from datetime import datetime
from typing import Optional

from sqlalchemy import Boolean, DateTime, Float, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class BuildingSeries(Base):
    __tablename__ = "building_series"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    name: Mapped[str] = mapped_column(String(255), nullable=False, unique=True, index=True)

    normalized_name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        unique=True,
        index=True,
    )

    construction_type: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    service_life: Mapped[int] = mapped_column(Integer, nullable=False)

    series_coefficient: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)

    is_panel: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    is_typical: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False,
    )