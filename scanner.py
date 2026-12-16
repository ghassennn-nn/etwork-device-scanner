
import subprocess
import xml.etree.ElementTree as ET
import sqlite3
import ipaddress
from datetime import datetime


def detect_network():
    # Detect the interface used by the default route
    route = subprocess.run(
        ["ip", "-4", "route", "show", "default"],
        capture_output=True,
        text=True
    )

    if route.returncode != 0 or not route.stdout.strip():
        raise Exception("No active network connection found.")

    interface = None
    for line in route.stdout.splitlines():
        parts = line.split()
        if "dev" in parts:
            interface = parts[parts.index("dev") + 1]
            break

    if not interface:
        raise Exception("Could not detect the active network interface.")

    # Get the IPv4 address and subnet of that interface
    address_result = subprocess.run(
        ["ip", "-o", "-4", "addr", "show", "dev", interface, "scope", "global"],
        capture_output=True,
        text=True
    )

    for line in address_result.stdout.splitlines():
        parts = line.split()

        if "inet" in parts:
            cidr = parts[parts.index("inet") + 1]
            interface_info = ipaddress.ip_interface(cidr)

            if interface_info.ip.is_private:
                return str(interface_info.network)

    raise Exception("No private IPv4 network found on " + interface)


def scan_network():

    network = detect_network()

    conn = sqlite3.connect("scanner.db")
    cursor = conn.cursor()

    try:
        cursor.execute("SELECT DISTINCT ip FROM devices")
        old_devices = {row[0] for row in cursor.fetchall()}

        cursor.execute("""
            SELECT id FROM scans
            ORDER BY id DESC
            LIMIT 1
        """)

        last_scan = cursor.fetchone()
        previous_devices = set()

        if last_scan:
            cursor.execute(
                "SELECT ip FROM devices WHERE scan_id = ?",
                (last_scan[0],)
            )
            previous_devices = {row[0] for row in cursor.fetchall()}

        # Scan the automatically detected network
        result = subprocess.run(
            ["nmap", "-sn", "-oX", "-", network],
            capture_output=True,
            text=True,
            timeout=300
        )

        if result.returncode != 0:
            raise Exception(result.stderr or "Nmap scan failed")

        root = ET.fromstring(result.stdout)

        scan_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        cursor.execute(
            "INSERT INTO scans (scan_time) VALUES (?)",
            (scan_time,)
        )

        scan_id = cursor.lastrowid
        current_devices = set()
        new_devices = []

        for host in root.findall("host"):

            status = host.find("status").get("state")

            if status == "up":

                ip = host.find("address[@addrtype='ipv4']")
                mac = host.find("address[@addrtype='mac']")

                ip_address = ip.get("addr") if ip is not None else "Unknown"
                mac_address = mac.get("addr") if mac is not None else "Unknown"

                current_devices.add(ip_address)

                cursor.execute("""
                    INSERT INTO devices (ip, mac, scan_id)
                    VALUES (?, ?, ?)
                """, (ip_address, mac_address, scan_id))

                if ip_address not in old_devices:
                    new_devices.append(ip_address)

        missing_devices = sorted(previous_devices - current_devices)

        conn.commit()

        return {
            "scan_id": scan_id,
            "network": network,
            "total": len(current_devices),
            "new": new_devices,
            "missing": missing_devices
        }

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()
