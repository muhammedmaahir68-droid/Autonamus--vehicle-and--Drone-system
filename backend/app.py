# app.py
import os
from flask import Flask, jsonify, send_from_directory
from simulator import vehicle_state, start_simulation

app = Flask(__name__)

# Fix 1: Use absolute paths for the frontend directory to avoid "File not found" errors
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FRONTEND_DIR = os.path.join(BASE_DIR, "../frontend")

# Fix 2: Add CORS headers to allow the frontend to connect from anywhere
@app.after_request
def add_cors(response):
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type"
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
    return response

@app.route("/start", methods=["GET", "POST"])
def start():
    vehicle_state["status"] = "MOVING"
    vehicle_state["log"].append("Mission started")
    return jsonify({"message": "Mission started"})

@app.route("/state")
def get_state():
    return jsonify(vehicle_state)

@app.route("/")
def index():
    return send_from_directory(FRONTEND_DIR, "index.html")

@app.route("/<path:filename>")
def static_files(filename):
    return send_from_directory(FRONTEND_DIR, filename)


if __name__ == "__main__":
    # Fix 3: Only start simulation in the reloader process to prevent double execution
    if os.environ.get("WERKZEUG_RUN_MAIN") == "true":
        start_simulation()
    app.run(debug=True)
