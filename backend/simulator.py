# simulator.py
import time
import threading

# GLOBAL VEHICLE STATE
vehicle_state = {
    "position": [0, 0],
    "destination": [15, 15],
    "battery": 100,
    "network": "GOOD",     # GOOD / WEAK / DEAD (future use)
    "latency": 50,         # ms (future use)
    "status": "IDLE",      # IDLE / MOVING / COMPLETED / FAILED
    "log": []
}
DEAD_ZONES = [(15, 1), (5, 0), (7, 5)]



def simulation_loop():
    while True:
        print("Simulation loop running...")

        if vehicle_state["status"] == "MOVING":
            # battery drain
            vehicle_state["battery"] -= 1

            # simple movement (right then down)
            if vehicle_state["position"][0] < vehicle_state["destination"][0]:
                vehicle_state["position"][0] += 1
            elif vehicle_state["position"][1] < vehicle_state["destination"][1]:
                vehicle_state["position"][1] += 1
            else:
                vehicle_state["status"] = "COMPLETED"
                vehicle_state["log"].append("Mission completed")
                time.sleep(1)
                continue

            pos = tuple(vehicle_state["position"])
            if pos in DEAD_ZONES:
                vehicle_state["network"] = "DEAD"
            else:
                vehicle_state["network"] = "GOOD"
            

            # safety check
            if vehicle_state["battery"] <= 0:
                vehicle_state["status"] = "FAILED"
                vehicle_state["log"].append("Battery exhausted")
                time.sleep(1)
                continue

            # SIMPLE LIVE LOG (every second)
            vehicle_state["log"].append(
            f"Pos: {vehicle_state['position']} | "
            f"Battery: {vehicle_state['battery']}% | "
            f"Network: {vehicle_state['network']}")

            # limit log size
            if len(vehicle_state["log"]) > 15:
                vehicle_state["log"] = vehicle_state["log"][-15:]
            
            if vehicle_state["network"] == "DEAD":
                vehicle_state["status"] = "FAILED"
                vehicle_state["log"].append("Entered network dead zone")


        time.sleep(1)


def start_simulation():
    thread = threading.Thread(target=simulation_loop)
    thread.daemon = True
    thread.start()

