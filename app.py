
from flask import Flask, render_template, redirect, url_for, flash, Response
import sqlite3
import csv
import io
from scanner import scan_network
from database import init_db

app = Flask(__name__)
app.secret_key = "scanner-project-key"
init_db()


def get_db():
    conn = sqlite3.connect("scanner.db")
    conn.row_factory = sqlite3.Row
    return conn


@app.route("/")
def dashboard():
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("SELECT id FROM scans ORDER BY id DESC LIMIT 1")
    last_scan = cursor.fetchone()

    devices = []

    if last_scan:
        cursor.execute("""
            SELECT ip, mac, scan_id FROM devices
            WHERE scan_id = ?
        """, (last_scan["id"],))
        devices = cursor.fetchall()

    conn.close()

    return render_template(
        "index.html",
        devices=devices,
        total_devices=len(devices)
    )


@app.route("/scan", methods=["POST"])
def start_scan():
    try:
        result = scan_network()
        flash(
            f"Scan completed! {result['total']} devices found. "
            f"New: {len(result['new'])}, "
            f"Missing: {len(result['missing'])}",
            "success"
        )
    except Exception as error:
        flash(f"Scan failed: {error}", "error")

    return redirect(url_for("dashboard"))


@app.route("/history")
def history():
    conn = get_db()

    scans = conn.execute("""
        SELECT scans.id, scans.scan_time,
        COUNT(devices.id) AS total_devices
        FROM scans
        LEFT JOIN devices ON scans.id = devices.scan_id
        GROUP BY scans.id
        ORDER BY scans.id DESC
    """).fetchall()

    conn.close()
    return render_template("history.html", scans=scans)


@app.route("/scan/<int:scan_id>")
def scan_details(scan_id):
    conn = get_db()

    scan = conn.execute(
        "SELECT * FROM scans WHERE id = ?", (scan_id,)
    ).fetchone()

    if scan is None:
        conn.close()
        return "Scan not found", 404

    devices = conn.execute("""
        SELECT ip, mac FROM devices
        WHERE scan_id = ?
    """, (scan_id,)).fetchall()

    conn.close()

    return render_template(
        "scan_details.html",
        scan=scan,
        devices=devices
    )


@app.route("/export/<int:scan_id>")
def export_csv(scan_id):
    conn = get_db()

    scan = conn.execute(
        "SELECT * FROM scans WHERE id = ?", (scan_id,)
    ).fetchone()

    if scan is None:
        conn.close()
        return "Scan not found", 404

    devices = conn.execute("""
        SELECT ip, mac FROM devices
        WHERE scan_id = ?
    """, (scan_id,)).fetchall()

    conn.close()

    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow(["Scan ID", "Scan Date", "IP Address", "MAC Address"])

    for device in devices:
        writer.writerow([
            scan["id"],
            scan["scan_time"],
            device["ip"],
            device["mac"]
        ])

    response = Response(
        output.getvalue(),
        mimetype="text/csv"
    )

    response.headers["Content-Disposition"] = (
        f"attachment; filename=scan_{scan_id}.csv"
    )

    return response


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
