# app.py
import os
from flask import Flask, jsonify, request, send_from_directory
from simulator import vehicle_state, start_simulation, reset_simulation, stop_all_vehicles, OBSTACLES, NETWORK_HOLES

app = Flask(__name__)

# Define the absolute path to the frontend directory
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FRONTEND_DIR = os.path.join(BASE_DIR, "../frontend")

@app.route("/start", methods=["GET", "POST"])
def start():
    reset_simulation()
    return jsonify({"message": "Mission Restarted"})

@app.route("/stop", methods=["POST"])
def stop():
    stop_all_vehicles()
    return jsonify({"message": "Mission Stopped"})

@app.route("/state")
def get_state():
    return jsonify({
        "vehicle_state": vehicle_state,
        "obstacles": OBSTACLES,
        "network_holes": NETWORK_HOLES
    })

@app.route("/set_destination", methods=["POST"])
def set_destination():
    data = request.json
    v_id = int(data.get("id"))
    target = [int(data.get("x")), int(data.get("y"))]
    
    if tuple(target) in OBSTACLES or tuple(target) in NETWORK_HOLES:
        return jsonify({"error": "Destination is invalid"}), 400
    
    for v in vehicle_state["vehicles"]:
        if v["id"] == v_id:
            v["destination"] = target
            v["status"] = "MOVING"
            v["path"] = [] # Reset path to trigger recalculation
            v["log"].append(f"Instruction: Moving to {target}")
            return jsonify({"message": "Destination Set"})
    return jsonify({"error": "Vehicle not found"}), 404

@app.route("/")
def index():
    return send_from_directory(FRONTEND_DIR, "index.html")

@app.route("/<path:filename>")
def static_files(filename):
    return send_from_directory(FRONTEND_DIR, filename)


if __name__ == "__main__":
    start_simulation()
    app.run(debug=True)
