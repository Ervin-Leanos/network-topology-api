from datetime import datetime, timezone

from sqlalchemy import insert, update

from app.database.connection import engine
from app.models.sync_run import SyncRun


def start_sync_run() -> int:
    """Create a running synchronization record."""

    with engine.begin() as connection:
        statement = (
            insert(SyncRun)
            .values(
                status="running",
                nodes_processed=0,
                edges_processed=0,
            )
            .returning(SyncRun.id)
        )

        return connection.execute(statement).scalar_one()


def finish_sync_run(
    run_id: int,
    status: str,
    nodes_processed: int = 0,
    edges_processed: int = 0,
    error_message: str | None = None,
) -> None:
    """Record the final result of a synchronization."""

    if status not in {"success", "failed"}:
        raise ValueError("Invalid synchronization status")

    with engine.begin() as connection:
        statement = (
            update(SyncRun)
            .where(SyncRun.id == run_id)
            .values(
                status=status,
                finished_at=datetime.now(timezone.utc),
                nodes_processed=nodes_processed,
                edges_processed=edges_processed,
                error_message=error_message,
            )
        )

        connection.execute(statement)
