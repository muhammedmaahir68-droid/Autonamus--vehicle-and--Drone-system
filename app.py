# app.py
from flask import Flask, jsonify
from simulator import vehicle_state, start_simulation

app = Flask(__name__)

@app.route("/start", methods=["GET", "POST"])
def start():
    vehicle_state["status"] = "MOVING"
    vehicle_state["log"].append("Mission started")
    return jsonify({"message": "Mission started"})

@app.route("/state")
def get_state():
    return jsonify(vehicle_state)

if __name__ == "__main__":
    start_simulation()
    app.run(debug=True)
