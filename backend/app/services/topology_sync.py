from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert

from app.database.connection import engine
from app.models.topology_node import TopologyNode
from app.models.topology_edge import TopologyEdge


def synchronize_topology(topology: dict) -> dict:
    """Save discovered topology nodes and edges in PostgreSQL."""

    nodes = topology.get("nodes", [])
    edges = topology.get("edges", [])

    now = datetime.now(timezone.utc)

    node_ids = {}
    saved_nodes = 0
    saved_edges = 0

    # One transaction for the complete snapshot.
    with engine.begin() as connection:

        # Step 1: Insert or update every node.
        for node in nodes:
            external_id = node["id"]

            statement = insert(TopologyNode).values(
                external_id=external_id,
                label=node["label"],
                node_type=node["type"],
                status=node.get("status"),
                source=external_id.split(":")[0],
                metadata_={
                    "image": node.get("image"),
                    "vmid": node.get("vmid"),
                },
                first_seen=now,
                last_seen=now,
            )

            statement = statement.on_conflict_do_update(
                index_elements=["external_id"],
                set_={
                    "label": statement.excluded.label,
                    "node_type": statement.excluded.node_type,
                    "status": statement.excluded.status,
                    "metadata": statement.excluded.metadata,
                    "last_seen": now,
                },
            ).returning(TopologyNode.id)

            node_id = connection.execute(statement).scalar_one()

            node_ids[external_id] = node_id
            saved_nodes += 1

        # Step 2: Insert or update relationships.
        for edge in edges:
            source_id = node_ids.get(edge["source"])
            target_id = node_ids.get(edge["target"])

            if source_id is None or target_id is None:
                continue

            statement = insert(TopologyEdge).values(
                source_node_id=source_id,
                target_node_id=target_id,
                relationship=edge["relationship"],
                first_seen=now,
                last_seen=now,
            )

            statement = statement.on_conflict_do_update(
                index_elements=[
                    "source_node_id",
                    "target_node_id",
                    "relationship",
                ],
                set_={"last_seen": now},
            )

            connection.execute(statement)
            saved_edges += 1

    return {
        "status": "synchronized",
        "nodes_processed": saved_nodes,
        "edges_processed": saved_edges,
        "timestamp": now.isoformat(),
    }
