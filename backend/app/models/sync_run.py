from datetime import datetime

from sqlalchemy import (
    BigInteger,
    Identity,
    Integer,
    String,
    Text,
    func,
)

from sqlalchemy.dialects.postgresql import TIMESTAMP
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class SyncRun(Base):
    __tablename__ = "sync_runs"

    id: Mapped[int] = mapped_column(
        BigInteger,
        Identity(always=True),
        primary_key=True,
    )

    started_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    finished_at: Mapped[datetime | None] = mapped_column(
        TIMESTAMP(timezone=True),
    )

    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    nodes_processed: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
    )

    edges_processed: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
    )

    error_message: Mapped[str | None] = mapped_column(
        Text,
    )
