
from datetime import datetime
from typing import Any

from sqlalchemy import BigInteger, Identity, String, Text, func
from sqlalchemy.dialects.postgresql import INET, MACADDR, JSONB, TIMESTAMP
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class Device(Base):
    __tablename__ = "devices"

    id: Mapped[int] = mapped_column(
        BigInteger,
        Identity(always=True),
        primary_key=True
    )

    hostname: Mapped[str | None] = mapped_column(String(255))

    ip_address: Mapped[Any | None] = mapped_column(INET)

    mac_address: Mapped[Any | None] = mapped_column(MACADDR)

    manufacturer: Mapped[str | None] = mapped_column(Text)

    device_type: Mapped[str | None] = mapped_column(String(100))

    status: Mapped[str | None] = mapped_column(String(20))

    metadata_: Mapped[dict] = mapped_column(
        "metadata",
        JSONB,
        nullable=False,
        server_default="'{}'::jsonb"
    )

    first_seen: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True),
        nullable=False,
        server_default=func.now()
    )

    last_seen: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True),
        nullable=False,
        server_default=func.now()
    )
