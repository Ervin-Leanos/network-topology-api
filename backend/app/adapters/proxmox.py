import os

import httpx


class ProxmoxAdapter:
    """Read-only adapter for Proxmox VE."""

    def __init__(self):
        self.base_url = os.environ.get("PROXMOX_URL", "").rstrip("/")
        self.token_id = os.environ.get("PROXMOX_TOKEN_ID", "")
        self.token_secret = os.environ.get("PROXMOX_TOKEN_SECRET", "")
        self.ca_cert = os.environ.get(
            "PROXMOX_CA_CERT",
            "/app/certs/proxmox-ca.pem"
        )

    def _get_headers(self):
        """Create authentication headers for Proxmox."""
        if not all([
            self.base_url,
            self.token_id,
            self.token_secret
        ]):
            raise ValueError("Proxmox API configuration is missing")

        return {
            "Authorization": (
                f"PVEAPIToken={self.token_id}={self.token_secret}"
            )
        }

    async def get_nodes(self):
        """Retrieve available Proxmox nodes."""

        async with httpx.AsyncClient(
            timeout=10.0,
            verify=self.ca_cert
        ) as client:
            response = await client.get(
                f"{self.base_url}/api2/json/nodes",
                headers=self._get_headers()
            )

            response.raise_for_status()
            return response.json()["data"]

    async def get_vms(self, node: str):
        """Retrieve virtual machines on a Proxmox node."""

        async with httpx.AsyncClient(
            timeout=10.0,
            verify=self.ca_cert
        ) as client:
            response = await client.get(
                f"{self.base_url}/api2/json/nodes/{node}/qemu",
                headers=self._get_headers()
            )

            response.raise_for_status()
            return response.json()["data"]
    
    async def get_containers(self, node: str):
        """Retrieve LXC containers on a Proxmox node."""

        async with httpx.AsyncClient(
            timeout=10.0,
            verify=self.ca_cert
        ) as client:
            response = await client.get(
                f"{self.base_url}/api2/json/nodes/{node}/lxc",
                headers=self._get_headers()
            )

            response.raise_for_status()
            return response.json()["data"]

