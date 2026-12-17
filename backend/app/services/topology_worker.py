import argparse
import asyncio
import json
import logging
import os

from app.topology.builder import build_topology
from app.services.topology_sync import synchronize_topology
from app.services.sync_history import (
    start_sync_run,
    finish_sync_run,
)


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)

logger = logging.getLogger("topology_worker")


async def synchronize_once():
    run_id = start_sync_run()

    try:
        vmid = int(os.environ["DOCKER_HOST_VMID"])

        logger.info(
            "Starting topology synchronization (run %s)",
            run_id,
        )

        topology = await build_topology(
            docker_host_vmid=vmid
        )

        nodes = topology["nodes"]
        edges = topology["edges"]

        if not nodes:
            raise RuntimeError(
                "Discovery returned no nodes."
            )

        node_ids = {node["id"] for node in nodes}

        if len(node_ids) != len(nodes):
            raise RuntimeError(
                "Duplicate topology node IDs detected."
            )

        for edge in edges:
            if edge["source"] not in node_ids:
                raise RuntimeError("Unknown edge source.")

            if edge["target"] not in node_ids:
                raise RuntimeError("Unknown edge target.")

        result = synchronize_topology(topology)

        finish_sync_run(
            run_id=run_id,
            status="success",
            nodes_processed=result["nodes_processed"],
            edges_processed=result["edges_processed"],
        )

        logger.info(
            "Synchronization successful: %s",
            json.dumps(result),
        )

        return result

    except Exception as exc:
        logger.exception(
            "Topology synchronization failed (run %s)",
            run_id,
        )

        # Use a concise error category in persistent history.
        # Full traceback remains in container logs.
        try:
            finish_sync_run(
                run_id=run_id,
                status="failed",
                error_message=type(exc).__name__,
            )
        except Exception:
            logger.exception(
                "Unable to save failure status for run %s",
                run_id,
            )

        raise


async def run_forever(interval_seconds: int):
    while True:
        try:
            await synchronize_once()
        except Exception:
            logger.error(
                "Synchronization failed; retrying next cycle."
            )

        await asyncio.sleep(interval_seconds)


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--once",
        action="store_true",
    )

    parser.add_argument(
        "--interval",
        type=int,
        default=300,
    )

    args = parser.parse_args()

    if args.once:
        asyncio.run(synchronize_once())
    else:
        if args.interval < 60:
            parser.error("Interval must be at least 60 seconds")

        asyncio.run(run_forever(args.interval))


if __name__ == "__main__":
    main()
