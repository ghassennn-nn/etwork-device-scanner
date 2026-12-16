# Network Device Scanner

## Project Overview

Network Device Scanner is a web-based application designed to discover and monitor devices connected to a local network.

The application automatically detects the active private IPv4 network, scans it using Nmap, stores scan results in an SQLite database, and displays discovered devices through a Flask dashboard.

## Features

- Automatic network detection.
- Network discovery using Nmap.
- IP and MAC address detection.
- Device inventory.
- New device detection.
- Missing device detection.
- Scan history.
- Detailed scan reports.
- CSV export.
- Web dashboard.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Nmap | Network discovery |
| Flask | Web application |
| SQLite | Database |
| HTML | Web page structure |
| CSS | User interface |
| XML | Nmap result parsing |
| CSV | Export scan results |

## Project Structure

```text
network-device-scanner/
│
├── app.py
├── scanner.py
├── templates/
│   ├── index.html
│   ├── history.html
│   └── scan_details.html
│
├── .gitignore
└── README.md
