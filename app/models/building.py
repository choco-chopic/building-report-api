from datetime import datetime
from typing import Optional

from sqlalchemy import Boolean, DateTime, Float, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Building(Base):
    __tablename__ = "buildings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    external_id: Mapped[int] = mapped_column(
        Integer,
        unique=True,
        nullable=False,
        index=True,
    )

    address: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    district: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    street: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    house_number: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    building: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    letter: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)

    series: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    build_year: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    reconstruction_year: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    building_area: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    living_area: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    non_living_area: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    mansard_area: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    basement_area: Mapped[Optional[float]] = mapped_column(Float, nullable=True)

    stairs_count: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    storeys_count: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    residents_count: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    lift_count: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    lift_repair_year: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    lift_reconstruction_year: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    roof_metal_area: Mapped[Optional[float]] = mapped_column(Float, nullable=True)

    management_company: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    failure_flag: Mapped[Optional[bool]] = mapped_column(Boolean, nullable=True)

    heating_central: Mapped[Optional[bool]] = mapped_column(Boolean, nullable=True)
    heating_auto: Mapped[Optional[bool]] = mapped_column(Boolean, nullable=True)
    heating_fire: Mapped[Optional[bool]] = mapped_column(Boolean, nullable=True)

    hot_water: Mapped[Optional[bool]] = mapped_column(Boolean, nullable=True)
    hot_water_gas: Mapped[Optional[bool]] = mapped_column(Boolean, nullable=True)
    hot_water_wood: Mapped[Optional[bool]] = mapped_column(Boolean, nullable=True)

    electro: Mapped[Optional[bool]] = mapped_column(Boolean, nullable=True)

    gas_central: Mapped[Optional[bool]] = mapped_column(Boolean, nullable=True)
    gas_noncentral: Mapped[Optional[bool]] = mapped_column(Boolean, nullable=True)

    refuse_chute: Mapped[Optional[bool]] = mapped_column(Boolean, nullable=True)

    raw_number: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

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

    repairs = relationship(
        "BuildingRepair",
        back_populates="building",
        cascade="all, delete-orphan",
    )