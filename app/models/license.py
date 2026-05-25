from datetime import datetime
from enum import Enum
from uuid import uuid4

from sqlalchemy import DateTime, Enum as SqlEnum, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.session import Base


# Enum Python (hérite de str + Enum): les valeurs restent comparables comme chaînes.
class LicenseStatus(str, Enum):
    ACTIVE = "ACTIVE"
    EXPIRED = "EXPIRED"
    SUSPENDED = "SUSPENDED"
    REVOKED = "REVOKED"


class ActivationStatus(str, Enum):
    ACTIVE = "ACTIVE"
    DEACTIVATED = "DEACTIVATED"
    BLOCKED = "BLOCKED"


# Modèle ORM mappé à la table SQL `licenses`.
class License(Base):
    __tablename__ = "licenses"

    # `Mapped[type]` + `mapped_column(...)` = colonne SQLAlchemy typée (style v2).
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    product_id: Mapped[str] = mapped_column(String(36), nullable=False)
    customer_id: Mapped[str] = mapped_column(String(36), nullable=False)
    license_key_hash: Mapped[str] = mapped_column(String(128), unique=True, nullable=False)
    plan: Mapped[str] = mapped_column(String(32), nullable=False)
    status: Mapped[LicenseStatus] = mapped_column(SqlEnum(LicenseStatus), nullable=False, default=LicenseStatus.ACTIVE)
    max_activations: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    starts_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    grace_period_hours: Mapped[int] = mapped_column(Integer, nullable=False, default=72)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)


# Modèle ORM mappé à la table SQL `machine_activations`.
class MachineActivation(Base):
    __tablename__ = "machine_activations"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    license_id: Mapped[str] = mapped_column(String(36), ForeignKey("licenses.id"), nullable=False)
    machine_fingerprint_hash: Mapped[str] = mapped_column(String(128), nullable=False)
    machine_label: Mapped[str | None] = mapped_column(String(120), nullable=True)
    status: Mapped[ActivationStatus] = mapped_column(SqlEnum(ActivationStatus), nullable=False, default=ActivationStatus.ACTIVE)
    app_version: Mapped[str | None] = mapped_column(String(64), nullable=True)
    os_name: Mapped[str | None] = mapped_column(String(64), nullable=True)
    last_validated_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
