# simulator.py
import time
import threading

# GLOBAL VEHICLE STATE
vehicle_state = {
    "position": [0, 0],
    "destination": [4, 4],
    "battery": 100,
    "network": "GOOD",     # GOOD / WEAK / DEAD
    "latency": 50,         # ms
    "status": "IDLE",      # IDLE / MOVING / COMPLETED
    "path": [],
    "log": []
}
def simulation_loop():
    while True:
        print("Simulation loop running...")
        if vehicle_state["status"] == "MOVING":
            # simulate battery drain
            vehicle_state["battery"] -= 1

            # simple movement (right then down)
            if vehicle_state["position"][0] < vehicle_state["destination"][0]:
                vehicle_state["position"][0] += 1
            elif vehicle_state["position"][1] < vehicle_state["destination"][1]:
                vehicle_state["position"][1] += 1
            else:
                vehicle_state["status"] = "COMPLETED"
                vehicle_state["log"].append("Mission completed")

            # safety
            if vehicle_state["battery"] <= 0:
                vehicle_state["status"] = "FAILED"
                vehicle_state["log"].append("Battery exhausted")

        time.sleep(1)
def start_simulation():
    thread = threading.Thread(target=simulation_loop)
    thread.daemon = True
    thread.start()
