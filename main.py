
from flask import Flask, request, jsonify
import subprocess
import shutil
import re

app = Flask(__name__)

# JARVIS configuration
HOST = "127.0.0.1"
PORT = 8003


@app.after_request
def add_headers(response):
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type"
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
    return response


@app.route("/")
def home():
    return jsonify({
        "assistant": "JARVIS",
        "status": "online",
        "message": "All systems are ready."
    })


@app.route("/api/health")
def health():
    return jsonify({
        "assistant": "JARVIS",
        "status": "success",
        "message": "Backend is running"
    })


@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    message = str(data.get("message", "")).strip()

    if not message:
        return jsonify({
            "status": "error",
            "response": "Please enter a message."
        }), 400

    answer = (
        "Hello! I am JARVIS. "
        "All systems are ready. How may I assist you?"
    )

    return jsonify({
        "assistant": "JARVIS",
        "mode": "offline",
        "response": answer,
        "status": "success"
    })


def run_adb(args):
    if not shutil.which("adb"):
        return None, "ADB is not installed."

    try:
        result = subprocess.run(
            ["adb"] + args,
            capture_output=True,
            text=True,
            timeout=20
        )
        return result, None
    except subprocess.TimeoutExpired:
        return None, "ADB command timed out."
    except Exception as error:
        return None, str(error)


@app.route("/api/adb/status")
def adb_status():
    result, error = run_adb(["devices"])

    if error:
        return jsonify({
            "status": "error",
            "message": error
        }), 500

    return jsonify({
        "status": "success",
        "devices": result.stdout
    })


@app.route("/api/adb/pair", methods=["POST"])
def adb_pair():
    data = request.get_json(silent=True) or {}

    host = str(data.get("host", "")).strip()
    port = str(data.get("port", "")).strip()
    code = str(data.get("code", "")).strip()

    if not re.fullmatch(r"[0-9a-fA-F:.]+", host):
        return jsonify({"status": "error",
                        "message": "Invalid IP address."}), 400

    if not port.isdigit() or not 1 <= int(port) <= 65535:
        return jsonify({"status": "error",
                        "message": "Invalid pairing port."}), 400

    if not re.fullmatch(r"\d{6}", code):
        return jsonify({"status": "error",
                        "message": "Pairing code must have 6 digits."}), 400

    result, error = run_adb([
        "pair", f"{host}:{port}", code
    ])

    if error:
        return jsonify({"status": "error",
                        "message": error}), 500

    return jsonify({
        "status": "success" if result.returncode == 0 else "error",
        "message": result.stdout + result.stderr
    })


@app.route("/api/adb/connect", methods=["POST"])
def adb_connect():
    data = request.get_json(silent=True) or {}

    host = str(data.get("host", "")).strip()
    port = str(data.get("port", "")).strip()

    if not re.fullmatch(r"[0-9a-fA-F:.]+", host):
        return jsonify({"status": "error",
                        "message": "Invalid IP address."}), 400

    if not port.isdigit() or not 1 <= int(port) <= 65535:
        return jsonify({"status": "error",
                        "message": "Invalid connection port."}), 400

    result, error = run_adb([
        "connect", f"{host}:{port}"
    ])

    if error:
        return jsonify({"status": "error",
                        "message": error}), 500

    return jsonify({
        "status": "success" if result.returncode == 0 else "error",
        "message": result.stdout + result.stderr
    })


if __name__ == "__main__":
    print("Starting JARVIS backend...")
    app.run(host=HOST, port=PORT, debug=False)
  
