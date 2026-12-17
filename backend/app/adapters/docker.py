
import json
from pathlib import Path

DOCKER_INVENTORY_FILE = Path("/app/data/docker-containers.json")


def get_docker_containers() -> list:
    """Return a simplified, read-only Docker inventory."""

    if not DOCKER_INVENTORY_FILE.is_file():
        raise FileNotFoundError("Docker inventory snapshot is missing")

    with DOCKER_INVENTORY_FILE.open("r", encoding="utf-8") as file:
        containers = json.load(file)

    if not isinstance(containers, list):
        raise ValueError("Docker inventory must be a JSON list")

    inventory = []

    for container in containers:
        inventory.append({
            "id": container.get("ID"),
            "name": container.get("Names"),
            "image": container.get("Image"),
            "status": container.get("State"),
            "health": container.get("HealthStatus"),
            "ports": container.get("Ports"),
            "networks": container.get("Networks")
        })

    return inventory
