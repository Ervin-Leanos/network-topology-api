import ipaddress
from concurrent.futures import ThreadPoolExecutor, as_completed
from app.discovery.classifier import classify_device
from app.discovery.ping import ping_device
from app.discovery.hostname import resolve_hostname
from app.discovery.mac import load_mac_addresses
from app.discovery.vendor import load_vendors, identify_vendor


def scan_network(subnet: str, max_workers: int = 10) -> dict:
    """Discover ping-responsive devices on a private IPv4 subnet."""

    try:
        network = ipaddress.ip_network(subnet, strict=True)
    except ValueError:
        return {"error": "Invalid subnet"}

    if network.version != 4 or not network.is_private:
        return {"error": "Only private IPv4 subnets are supported"}

    if network.num_addresses > 256:
        return {"error": "Maximum supported subnet size is /24"}

    mac_addresses = load_mac_addresses()
    vendors = load_vendors()
    devices = []

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = [
            executor.submit(ping_device, str(ip))
            for ip in network.hosts()
        ]

        for future in as_completed(futures):
            result = future.result()

            if result["status"] == "online":
                result["hostname"] = resolve_hostname(
                    result["ip_address"]
                )

                result["mac_address"] = mac_addresses.get(
                    result["ip_address"]
                )

                result["manufacturer"] = identify_vendor(
                    result["mac_address"],
                    vendors
                )
                classification = classify_device(
                    result["hostname"],
                    result["manufacturer"]
                )

                result.update(classification)


                devices.append(result)

    devices.sort(
        key=lambda d: ipaddress.ip_address(d["ip_address"])
    )

    return {
        "subnet": str(network),
        "total": len(devices),
        "devices": devices
    }
