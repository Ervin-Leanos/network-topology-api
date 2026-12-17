
import subprocess
import ipaddress


def ping_device(ip_address: str) -> dict:
    """
    Check whether a device responds to an ICMP ping.
    """

    # Validate the IP address before using it
    try:
        ip = ipaddress.ip_address(ip_address)
    except ValueError:
        return {
            "ip_address": ip_address,
            "status": "invalid_ip"
        }

    # Run one ping with a one-second timeout
    try:
        result = subprocess.run(
            ["ping", "-c", "1", "-W", "1", str(ip)],
            capture_output=True,
            text=True,
            timeout=3,
            check=False
        )

        return {
            "ip_address": str(ip),
            "status": "online" if result.returncode == 0 else "no_response"
        }

    except (subprocess.TimeoutExpired, OSError):
        return {
            "ip_address": str(ip),
            "status": "error"
        }
