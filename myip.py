#!/usr/bin/env python3
"""
myip.py - Show your public IPv4/IPv6 address and your local addresses from the terminal.

Standard library only. Works on Windows, macOS and Linux.

Usage:
    python myip.py            # public IPv4 + IPv6, local addresses
    python myip.py --json     # machine-readable output
    python myip.py --check 100.64.1.1   # classify any address
"""

import argparse
import ipaddress
import json
import socket
import sys
import urllib.request

# Plain-text "what is my IP" endpoints. The -4 / -6 hosts only answer over that family.
ENDPOINTS = {
    4: ["https://api.ipify.org", "https://ipv4.icanhazip.com"],
    6: ["https://api6.ipify.org", "https://ipv6.icanhazip.com"],
}
TIMEOUT = 5


def fetch_public_ip(version: int) -> str | None:
    """Return the public address for one IP version, or None if unavailable."""
    for url in ENDPOINTS[version]:
        try:
            with urllib.request.urlopen(url, timeout=TIMEOUT) as resp:
                text = resp.read().decode().strip()
            ip = ipaddress.ip_address(text)
            if ip.version == version:
                return str(ip)
        except (OSError, ValueError):
            continue
    return None


def local_ip(version: int) -> str | None:
    """Find the local address the OS would use to reach the internet (no packet is sent)."""
    family, target = (socket.AF_INET, "8.8.8.8") if version == 4 else (socket.AF_INET6, "2001:4860:4860::8888")
    try:
        with socket.socket(family, socket.SOCK_DGRAM) as s:
            s.connect((target, 80))
            return s.getsockname()[0]
    except OSError:
        return None


def classify(value: str) -> dict:
    ip = ipaddress.ip_address(value)
    if ip.version == 4 and ip in ipaddress.ip_network("100.64.0.0/10"):
        kind = "shared (carrier-grade NAT)"
    elif ip.is_loopback:
        kind = "loopback"
    elif ip.is_link_local:
        kind = "link-local"
    elif ip.is_private:
        kind = "private"
    elif ip.is_multicast:
        kind = "multicast"
    elif ip.is_global:
        kind = "public"
    else:
        kind = "reserved"
    return {"address": str(ip), "version": ip.version, "type": kind}


def main() -> None:
    parser = argparse.ArgumentParser(description="Show your public and local IP addresses.")
    parser.add_argument("--json", action="store_true", help="print JSON")
    parser.add_argument("--check", metavar="IP", help="classify an IP address and exit")
    args = parser.parse_args()

    if args.check:
        try:
            result = classify(args.check)
        except ValueError:
            sys.exit(f"Not a valid IP address: {args.check}")
        print(json.dumps(result, indent=2) if args.json else f"{result['address']}: IPv{result['version']}, {result['type']}")
        return

    data = {
        "public_ipv4": fetch_public_ip(4),
        "public_ipv6": fetch_public_ip(6),
        "local_ipv4": local_ip(4),
        "local_ipv6": local_ip(6),
        "hostname": socket.gethostname(),
    }

    if args.json:
        print(json.dumps(data, indent=2))
        return

    labels = {
        "public_ipv4": "Public IPv4",
        "public_ipv6": "Public IPv6",
        "local_ipv4": "Local IPv4",
        "local_ipv6": "Local IPv6",
        "hostname": "Hostname",
    }
    width = max(len(v) for v in labels.values())
    for key, label in labels.items():
        print(f"{label:<{width}}  {data[key] or 'not available'}")

    if data["public_ipv4"] and data["local_ipv4"] and data["local_ipv4"] == data["public_ipv4"]:
        print("\nYour PC has the public IPv4 directly (no NAT).")
    if data["local_ipv4"] and classify(data["local_ipv4"])["type"].startswith("shared"):
        print("\nYour local address is in 100.64.0.0/10: you are probably behind carrier-grade NAT.")


if __name__ == "__main__":
    main()
