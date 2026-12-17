import asyncio
import os

from sqlalchemy import select, update

from app.database.connection import engine
from app.models.topology_node import TopologyNode
from app.topology.builder import build_topology


async def main():
    vmid = int(os.environ["DOCKER_HOST_VMID"])

    topology = await build_topology(docker_host_vmid=vmid)

    vm_nodes = [
        node for node in topology["nodes"]
        if node["type"] == "virtual_machine"
        and node.get("vmid") == vmid
    ]

    if len(vm_nodes) != 1:
        raise RuntimeError("Expected exactly one Docker host VM.")

    host_id = vm_nodes[0]["id"]

    docker_nodes = [
        node for node in topology["nodes"]
        if node["type"] == "docker_container"
    ]

    names = [node["label"] for node in docker_nodes]

    if len(names) != len(set(names)):
        raise RuntimeError("Duplicate live Docker names detected.")

    changes = []

    with engine.begin() as connection:
        for node in docker_nodes:
            name = node["label"]
            new_id = f"docker:{host_id}:{name}"

            matches = connection.execute(
                select(TopologyNode.id).where(
                    TopologyNode.node_type == "docker_container",
                    TopologyNode.label == name,
                )
            ).scalars().all()

            if len(matches) != 1:
                raise RuntimeError(
                    f"Expected one stored record for {name}, "
                    f"found {len(matches)}."
                )

            existing = matches[0]

            conflict = connection.execute(
                select(TopologyNode.id).where(
                    TopologyNode.external_id == new_id,
                    TopologyNode.id != existing,
                )
            ).scalar_one_or_none()

            if conflict is not None:
                raise RuntimeError(
                    f"Identity conflict for {name}: {new_id}"
                )

            changes.append((existing, name, new_id))

        for database_id, name, new_id in changes:
            connection.execute(
                update(TopologyNode)
                .where(TopologyNode.id == database_id)
                .values(external_id=new_id)
            )

            print(f"Migrated: {name} -> {new_id}")

    print(f"Successfully migrated {len(changes)} nodes.")


if __name__ == "__main__":
    asyncio.run(main())
