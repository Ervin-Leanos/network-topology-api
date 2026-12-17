
import ipaddress
import socket


def resolve_hostname(ip_address: str) -> str | None:
    """
    Attempt to identify a device using reverse DNS.
    Return None if no hostname can be resolved.
    """

    try:
        ip = ipaddress.ip_address(ip_address)

        hostname, _, _ = socket.gethostbyaddr(str(ip))

        return hostname.rstrip(".")

    except (ValueError, OSError):
        return None
