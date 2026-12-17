import os

from fastapi import FastAPI, HTTPException
from app.discovery.scanner import scan_network
from app.adapters.proxmox import ProxmoxAdapter
from app.adapters.docker import get_docker_containers
from app.topology.builder import build_topology
from sqlalchemy import text
from app.database.connection import get_connection

app = FastAPI(
    title="Network Topology API",
    description="A portable, vendor-independent network discovery and monitoring platform.",
    version="0.1.0"
)


@app.get("/")
def root():
    return {
        "application": "Network Topology API",
        "version": "0.1.0",
        "status": "running"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "service": "network-topology-api"
    }

@app.get("/devices")
def get_devices():
    return {
        "total": 0,
        "devices": []
    }

@app.get("/discovery/devices")
def discover_devices():
    subnet = os.environ["DISCOVERY_SUBNET"]

    result = scan_network(subnet, max_workers=10)

    if "error" in result:
        raise HTTPException(
            status_code=400,
            detail=result["error"]
        )

@app.get("/integrations/proxmox/nodes")
async def get_proxmox_nodes():
    try:
        adapter = ProxmoxAdapter()
        nodes = await adapter.get_nodes()

        return {
            "integration": "proxmox",
            "total": len(nodes),
            "nodes": nodes
        }

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Proxmox integration unavailable"
        )

@app.get("/integrations/proxmox/vms")
async def get_proxmox_vms():
    try:
        adapter = ProxmoxAdapter()

        nodes = await adapter.get_nodes()
        vms = []

        for node in nodes:
            node_name = node["node"]
            node_vms = await adapter.get_vms(node_name)

            for vm in node_vms:
                vm["node"] = node_name
                vms.append(vm)

        return {
            "integration": "proxmox",
            "total": len(vms),
            "vms": vms
        }

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Proxmox VM discovery unavailable"
        )

@app.get("/integrations/proxmox/containers")
async def get_proxmox_containers():
    try:
        adapter = ProxmoxAdapter()

        nodes = await adapter.get_nodes()
        containers = []

        for node in nodes:
            node_name = node["node"]
            node_containers = await adapter.get_containers(node_name)

            for container in node_containers:
                container["node"] = node_name
                containers.append(container)

        return {
            "integration": "proxmox",
            "total": len(containers),
            "containers": containers
        }

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Proxmox LXC discovery unavailable"
        )

@app.get("/integrations/docker/containers")
def list_docker_containers():
    try:
        containers = get_docker_containers()

        return {
            "integration": "docker",
            "total": len(containers),
            "containers": containers
        }

    except (FileNotFoundError, OSError, ValueError):
        raise HTTPException(
            status_code=503,
            detail="Docker inventory unavailable"
        )

@app.get("/topology")
async def get_topology():
    try:
        configured_vmid = os.environ.get("DOCKER_HOST_VMID", "").strip()

        docker_host_vmid = (
            int(configured_vmid)
            if configured_vmid
            else None
        )

        topology = await build_topology(
            docker_host_vmid=docker_host_vmid
        )

        return topology

    except ValueError:
        raise HTTPException(
            status_code=500,
            detail="Invalid topology configuration"
        )

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Topology discovery unavailable"
        )

@app.get("/database/devices")
def read_database_devices():
    try:
        with get_connection() as connection:
            result = connection.execute(
                text("""
                    SELECT
                        id,
                        hostname,
                        host(ip_address) AS ip_address,
                        manufacturer,
                        device_type,
                        status
                    FROM public.devices
                    ORDER BY id
                """)
            )

            devices = [
                dict(row)
                for row in result.mappings().all()
            ]

        return {
            "source": "postgresql",
            "total": len(devices),
            "devices": devices
        }

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Database unavailable"
        )



    return result

@app.get("/database/topology")
def read_stored_topology():
    try:
        from sqlalchemy import text
        from app.database.connection import get_connection

        with get_connection() as connection:
            node_rows = connection.execute(
                text("""
                    SELECT
                        id,
                        external_id,
                        label,
                        node_type,
                        status,
                        source
                    FROM public.topology_nodes
                    ORDER BY id
                """)
            ).mappings().all()

            edge_rows = connection.execute(
                text("""
                    SELECT
                        source.external_id AS source,
                        target.external_id AS target,
                        edge.relationship
                    FROM public.topology_edges AS edge
                    JOIN public.topology_nodes AS source
                      ON edge.source_node_id = source.id
                    JOIN public.topology_nodes AS target
                      ON edge.target_node_id = target.id
                    ORDER BY edge.id
                """)
            ).mappings().all()

        nodes = [
            {
                "id": row["external_id"],
                "label": row["label"],
                "type": row["node_type"],
                "status": row["status"],
                "source": row["source"]
            }
            for row in node_rows
        ]

        edges = [dict(row) for row in edge_rows]

        return {
            "source": "postgresql",
            "total_nodes": len(nodes),
            "total_edges": len(edges),
            "nodes": nodes,
            "edges": edges
        }

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Stored topology unavailable"
        )
