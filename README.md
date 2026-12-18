# Network Device Scanner

A Python and Flask application for discovering and monitoring devices connected to a local IPv4 network.

## Features
- Automatic network detection
- Nmap network discovery
- IP and MAC address detection
- Device inventory
- New and missing device detection
- Scan history
- Detailed scan reports
- CSV export
- Web dashboard
- Automatic SQLite database initialization

## Technologies
- Python 3
- Flask
- Nmap
- SQLite
- HTML / CSS

## Requirements
- Linux
- Python 3
- pip
- Nmap
- iproute2

## Installation

Clone the repository:

    git clone https://github.com/ghassennn-nn/etwork-device-scanner.git
    cd etwork-device-scanner

Install system dependencies:

    sudo apt update
    sudo apt install -y python3 python3-venv python3-pip nmap iproute2

Create a virtual environment:

    python3 -m venv .venv
    source .venv/bin/activate

Install Python dependencies:

    pip install -r requirements.txt

## Run

    python app.py

Open your browser:

    http://127.0.0.1:5000

## Security Notice

Only scan networks and devices that you own or have permission to test.

## Author

Ghassen
