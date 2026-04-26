from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Report(Base):
    __tablename__ = "reports"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    building_id: Mapped[int] = mapped_column(
        ForeignKey("buildings.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    external_id: Mapped[int] = mapped_column(Integer, nullable=False, index=True)

    address: Mapped[Optional[str]] = mapped_column(String, nullable=True)

    wear_percent: Mapped[float] = mapped_column(Float, nullable=False)
    wear_level: Mapped[str] = mapped_column(String(50), nullable=False)

    krt_risk_score: Mapped[float] = mapped_column(Float, nullable=False)
    krt_risk_level: Mapped[str] = mapped_column(String(50), nullable=False)

    final_status: Mapped[str] = mapped_column(String(50), nullable=False)

    report_data: Mapped[dict] = mapped_column(JSONB, nullable=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        nullable=False,
    )

    building = relationship("Building")