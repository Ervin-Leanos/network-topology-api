from datetime import datetime

from sqlalchemy import (
    BigInteger,
    Identity,
    String,
    Text,
    UniqueConstraint,
    func,
    text,
)

from sqlalchemy.dialects.postgresql import JSONB, TIMESTAMP
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class TopologyNode(Base):
    __tablename__ = "topology_nodes"

    __table_args__ = (
        UniqueConstraint(
            "external_id",
            name="uq_topology_nodes_external_id"
        ),
    )

    id: Mapped[int] = mapped_column(
        BigInteger,
        Identity(always=True),
        primary_key=True,
    )

    external_id: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    label: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    node_type: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    status: Mapped[str | None] = mapped_column(
        String(50),
    )

    source: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    metadata_: Mapped[dict] = mapped_column(
        "metadata",
        JSONB,
        nullable=False,
        server_default=text("'{}'::jsonb"),
    )

    first_seen: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    last_seen: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
