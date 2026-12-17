
from app.adapters.docker import get_docker_containers
from app.adapters.proxmox import ProxmoxAdapter


async def build_topology(docker_host_vmid: int | None = None) -> dict:
    """Build hosting relationships from Proxmox and Docker inventories."""

    adapter = ProxmoxAdapter()
    nodes = []
    edges = []

    proxmox_nodes = await adapter.get_nodes()

    for host in proxmox_nodes:
        host_name = host["node"]
        host_id = f"proxmox:{host_name}"

        nodes.append({
            "id": host_id,
            "label": host_name,
            "type": "proxmox_host",
            "status": host.get("status")
        })

        vms = await adapter.get_vms(host_name)

        for vm in vms:
            vm_id = f"vm:{host_name}:{vm['vmid']}"

            nodes.append({
                "id": vm_id,
                "label": vm.get("name") or f"VM {vm['vmid']}",
                "type": "virtual_machine",
                "status": vm.get("status"),
                "vmid": vm["vmid"]
            })

            edges.append({
                "source": host_id,
                "target": vm_id,
                "relationship": "hosts"
            })

            # Docker containers are linked only when the
            # Docker host VM is explicitly configured.
            if docker_host_vmid == vm["vmid"]:
                for container in get_docker_containers():
                    container_id = f"docker:{vm_id}:{container['name']}"

                    nodes.append({
                        "id": container_id,
                        "label": container["name"],
                        "type": "docker_container",
                        "status": container.get("status"),
                        "image": container.get("image")
                    })

                    edges.append({
                        "source": vm_id,
                        "target": container_id,
                        "relationship": "hosts"
                    })

        lxcs = await adapter.get_containers(host_name)

        for lxc in lxcs:
            lxc_id = f"lxc:{host_name}:{lxc['vmid']}"

            nodes.append({
                "id": lxc_id,
                "label": lxc.get("name") or f"LXC {lxc['vmid']}",
                "type": "lxc_container",
                "status": lxc.get("status")
            })

            edges.append({
                "source": host_id,
                "target": lxc_id,
                "relationship": "hosts"
            })

    return {
        "total_nodes": len(nodes),
        "total_edges": len(edges),
        "nodes": nodes,
        "edges": edges
    }
