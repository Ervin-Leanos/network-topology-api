from datetime import datetime

from sqlalchemy import (
    BigInteger,
    ForeignKey,
    Identity,
    String,
    UniqueConstraint,
    CheckConstraint,
    func,
)

from sqlalchemy.dialects.postgresql import TIMESTAMP
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class TopologyEdge(Base):
    __tablename__ = "topology_edges"

    __table_args__ = (
        UniqueConstraint(
            "source_node_id",
            "target_node_id",
            "relationship",
            name="uq_topology_edges_relationship",
        ),
        CheckConstraint(
            "source_node_id <> target_node_id",
            name="ck_topology_edges_no_self_link",
        ),
    )

    id: Mapped[int] = mapped_column(
        BigInteger,
        Identity(always=True),
        primary_key=True,
    )

    source_node_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey(
            "topology_nodes.id",
            ondelete="CASCADE",
        ),
        nullable=False,
        index=True,
    )

    target_node_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey(
            "topology_nodes.id",
            ondelete="CASCADE",
        ),
        nullable=False,
        index=True,
    )

    relationship: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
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
