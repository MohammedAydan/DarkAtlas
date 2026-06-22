import enum
import uuid
from datetime import datetime, timezone
from typing import List, Dict, Any
from sqlalchemy import String, DateTime, ForeignKey, Enum, Index, UUID, JSON
from sqlalchemy.dialects.postgresql import JSONB, UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import Base

def get_utc_now() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)

class AssetType(str, enum.Enum):
    DOMAIN = "domain"
    SUBDOMAIN = "subdomain"
    IP = "ip"

class AssetStatus(str, enum.Enum):
    ACTIVE = "active"
    STALE = "stale"
    ARCHIVED = "archived"

# Use JSONB on PostgreSQL, fallback to standard JSON on SQLite
JSON_TYPE = JSONB().with_variant(JSON, "sqlite")

class Asset(Base):
    __tablename__ = "assets"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    type: Mapped[AssetType] = mapped_column(Enum(AssetType), nullable=False)
    value: Mapped[str] = mapped_column(String, nullable=False)
    status: Mapped[AssetStatus] = mapped_column(Enum(AssetStatus), default=AssetStatus.ACTIVE, nullable=False)
    first_seen: Mapped[datetime] = mapped_column(DateTime, default=get_utc_now, nullable=False)
    last_seen: Mapped[datetime] = mapped_column(DateTime, default=get_utc_now, nullable=False)
    source: Mapped[str] = mapped_column(String, nullable=False)
    tags: Mapped[List[str]] = mapped_column(JSON_TYPE, default=list, nullable=False)
    metadata_json: Mapped[Dict[str, Any]] = mapped_column("metadata", JSON_TYPE, default=dict, nullable=False)

    __table_args__ = (
        Index("ix_assets_type", "type"),
        Index("ix_assets_value", "value"),
        Index("ix_assets_status", "status"),
        Index("ix_assets_type_value", "type", "value", unique=True),
    )

class AssetRelationship(Base):
    __tablename__ = "asset_relationships"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    source_asset_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("assets.id", ondelete="CASCADE"), nullable=False)
    target_asset_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("assets.id", ondelete="CASCADE"), nullable=False)
    relationship_type: Mapped[str] = mapped_column(String, nullable=False)

    source_asset: Mapped["Asset"] = relationship(
        "Asset",
        foreign_keys=[source_asset_id],
        backref="outgoing_relationships"
    )
    target_asset: Mapped["Asset"] = relationship(
        "Asset",
        foreign_keys=[target_asset_id],
        backref="incoming_relationships"
    )

    __table_args__ = (
        Index("ix_asset_relationships_source_target", "source_asset_id", "target_asset_id", unique=True),
    )

