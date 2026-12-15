import uuid
from datetime import datetime, timezone

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, Table, Column, Uuid, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

plan_server_groups = Table(
    "plan_server_groups",
    Base.metadata,
    Column("plan_id", Uuid(as_uuid=True), ForeignKey("plans.id"), primary_key=True),
    Column("server_group_id", Uuid(as_uuid=True), ForeignKey("server_groups.id"), primary_key=True),
)

server_group_members = Table(
    "server_group_members",
    Base.metadata,
    Column("server_group_id", Uuid(as_uuid=True), ForeignKey("server_groups.id"), primary_key=True),
    Column("server_id", Uuid(as_uuid=True), ForeignKey("servers.id"), primary_key=True),
)


class ServerGroup(Base):
    """Group of servers (e.g. Germany, Finland). Plans can be assigned to groups."""

    __tablename__ = "server_groups"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(128), nullable=False)
    country: Mapped[str] = mapped_column(String(64), nullable=False, default="Unknown")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    plans: Mapped[list["Plan"]] = relationship("Plan", secondary=plan_server_groups, back_populates="server_groups")
    servers: Mapped[list["Server"]] = relationship("Server", secondary=server_group_members, back_populates="groups")


class Plan(Base):
    """Subscription product: quota, duration, default price, active flag."""

    __tablename__ = "plans"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(128), nullable=False)
    description: Mapped[str] = mapped_column(String(1024), nullable=False, default="")
    data_quota_gb: Mapped[int] = mapped_column(Integer, nullable=True)
    duration_days: Mapped[int] = mapped_column(Integer, nullable=True)
    default_purchase_price: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    fallback_pricing_enabled: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    server_groups: Mapped[list["ServerGroup"]] = relationship("ServerGroup", secondary=plan_server_groups, back_populates="plans")
