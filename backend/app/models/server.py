import uuid
from datetime import datetime, timezone

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, Uuid, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.plan import ServerGroup, server_group_members


class Server(Base):
    """VPN server with capacity, allocation, health and maintenance status.

    Credentials/private keys are NEVER stored here or exposed to resellers.
    """

    __tablename__ = "servers"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(128), nullable=False)
    country_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("countries.id"), nullable=False)
    hosting_provider_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("hosting_providers.id"), nullable=False)
    hostname: Mapped[str] = mapped_column(String(255), nullable=False)
    public_ip: Mapped[str] = mapped_column(String(64), nullable=True)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="ACTIVE")
    capacity: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    current_allocation: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    health_status: Mapped[str] = mapped_column(String(32), nullable=False, default="HEALTHY")
    maintenance: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    groups: Mapped[list["ServerGroup"]] = relationship("ServerGroup", secondary=server_group_members, back_populates="servers")
