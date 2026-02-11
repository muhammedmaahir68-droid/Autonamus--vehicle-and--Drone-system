# simulator.py
import time
import threading
import math
import heapq
import random

# GLOBAL VEHICLE STATE
vehicle_state = {
    "vehicles": [], # Will hold list of 4 vehicles
    "traffic": [],  # Dynamic traffic (cars/buses)
    "humans": [],   # Unexpected humans
    "animals": [],  # Unexpected animals
    "bikes": [],    # Fast bikes
    "speed_breakers": [], # Static speed breakers
    "predicted_obstacles": [] # 5G Cooperative Perception Data
}
OBSTACLES = []
# Cleaned grid (removed walls), adding scattered object-like obstacles
OBSTACLES.extend([
    (2, 2), (3, 2), (16, 2),
    (5, 8), (5, 9), (5, 10), (5, 11),
    (14, 8), (14, 9), (14, 10), (14, 11),
    (8, 5), (9, 5), (10, 5), (11, 5),
    (8, 14), (9, 14), (10, 14), (11, 14),
    (2, 17), (3, 17), (16, 17), (17, 17)
])

NETWORK_HOLES = []
# Split poor network areas into two zones
for x in range(3, 7):
    for y in range(12, 16):
        NETWORK_HOLES.append((x, y))
for x in range(13, 17):
    for y in range(4, 8):
        NETWORK_HOLES.append((x, y))

OBSTACLES = [o for o in OBSTACLES if o not in NETWORK_HOLES] # Clear obstacles from 5G zone to ensure movement
RECHARGE_STATIONS = [(0, 0), (19, 0), (0, 19), (19, 19)] # Corners

def reset_simulation():
    vehicle_state["vehicles"] = []
    vehicle_state["traffic"] = []
    vehicle_state["humans"] = []
    vehicle_state["animals"] = []
    vehicle_state["bikes"] = []
    vehicle_state["speed_breakers"] = []
    vehicle_state["predicted_obstacles"] = []
    # Start positions inside the maze
    start_positions = [[1, 1]] # Single vehicle for clarity as per prompt
    colors = ["#ff4444"] # Red Car
    
    for i in range(len(start_positions)):
        vehicle_state["vehicles"].append({
            "id": i + 1,
            "color": colors[i],
            "position": start_positions[i],
            "destination": start_positions[i], # Start idle
            "battery": 100,
            "network": "GOOD",
            "signal_strength": 100,
            "status": "IDLE",
            "decision": "NORMAL_SPEED",
            "control_mode": "CLOUD", # CLOUD / 5G-EDGE
            "latency": 20, # ms
            "risk": "LOW",
            "path": [],
            "last_dir": (0, 0), # To track turns
            "history": [], # Track where the vehicle has travelled
            "wait_ticks": 0, # For braking/slowing logic
            "pause_ticks": 0, # For network pause
            "is_diverting": False, # Track diversion status
            "log": [f"Vehicle {i+1} Ready"]
        })

    # Add Real-time Traffic (Buses/Cars) moving in opposite directions
    vehicle_state["traffic"] = [
        {"id": "t1", "position": [10, 18], "dir": [0, -1]}, # Moving Up
        {"id": "t2", "position": [11, 1], "dir": [0, 1]},   # Moving Down
        {"id": "t3", "position": [1, 10], "dir": [1, 0]}    # Moving Right
    ]

    # Add Unexpected Obstacles
    vehicle_state["humans"] = [{"id": "h1", "position": [5, 5]}, {"id": "h2", "position": [14, 14]}]
    vehicle_state["animals"] = [{"id": "a1", "position": [8, 8]}]
    vehicle_state["bikes"] = [{"id": "b1", "position": [12, 5], "dir": [0, 1]}] # Bike moving down
    
    # Add Speed Breakers
    vehicle_state["speed_breakers"] = [(4, 4), (15, 15), (10, 10)]

    # Add 5G Predicted Obstacles (Invisible to normal sensors, visible via 5G)
    vehicle_state["predicted_obstacles"] = [(6, 6), (7, 6), (6, 7)]

def move_randomly(obj_list):
    for obj in obj_list:
        if random.random() < 0.3: # 30% chance to move
            dx, dy = random.choice([(0, 1), (0, -1), (1, 0), (-1, 0)])
            nx, ny = obj["position"][0] + dx, obj["position"][1] + dy
            if 0 <= nx < 20 and 0 <= ny < 20 and (nx, ny) not in OBSTACLES:
                obj["position"] = [nx, ny]

def stop_all_vehicles():
    for v in vehicle_state["vehicles"]:
        v["status"] = "STOPPED"
        v["decision"] = "STOPPED"
        v["log"].append("Simulation Stopped by User")

def heuristic(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])

def find_shortest_path(start, goal, dynamic_obstacles=None):
    if dynamic_obstacles is None: dynamic_obstacles = []
    start = tuple(start)
    goal = tuple(goal)
    
    if start == goal: return []
    if goal in OBSTACLES or goal in NETWORK_HOLES or goal in dynamic_obstacles: return [] # Fast fail if destination is blocked
    
    open_set = []
    heapq.heappush(open_set, (0, start))
    came_from = {}
    g_score = {start: 0}
    f_score = {start: heuristic(start, goal)}
    
    while open_set:
        current = heapq.heappop(open_set)[1]
        
        if current == goal:
            path = []
            while current in came_from:
                path.append(current)
                current = came_from[current]
            return path[::-1] # Return reversed path
        
        # Neighbors (Up, Down, Left, Right)
        for dx, dy in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
            neighbor = (current[0] + dx, current[1] + dy)
            
            # Check bounds and obstacles
            if not (0 <= neighbor[0] < 20 and 0 <= neighbor[1] < 20): continue
            if neighbor in OBSTACLES or neighbor in NETWORK_HOLES or neighbor in dynamic_obstacles: continue
            
            tentative_g = g_score[current] + 1
            if tentative_g < g_score.get(neighbor, float('inf')):
                came_from[neighbor] = current
                g_score[neighbor] = tentative_g
                f_score[neighbor] = tentative_g + heuristic(neighbor, goal)
                heapq.heappush(open_set, (f_score[neighbor], neighbor))
                
    return [] # No path found

def simulation_loop():
    while True:
        # Move Traffic Vehicles
        current_traffic_pos = []
        for t in vehicle_state["traffic"]:
            next_x = t["position"][0] + t["dir"][0]
            next_y = t["position"][1] + t["dir"][1]
            
            # Bounce if hitting walls or obstacles
            if 0 <= next_x < 20 and 0 <= next_y < 20 and (next_x, next_y) not in OBSTACLES and (next_x, next_y) not in NETWORK_HOLES:
                t["position"] = [next_x, next_y]
            else:
                t["dir"] = [-t["dir"][0], -t["dir"][1]] # Reverse direction
            
            current_traffic_pos.append(tuple(t["position"]))

        # Move Humans and Animals Randomly
        move_randomly(vehicle_state["humans"])
        move_randomly(vehicle_state["animals"])
        
        # Move Bikes (Fast)
        for b in vehicle_state["bikes"]:
            if random.random() < 0.8: # Move faster than humans
                nx = b["position"][0] + b["dir"][0]
                ny = b["position"][1] + b["dir"][1]
                if 0 <= nx < 20 and 0 <= ny < 20 and (nx, ny) not in OBSTACLES:
                    b["position"] = [nx, ny]
                else:
                    b["dir"] = [-b["dir"][0], -b["dir"][1]] # Reverse

        for v in vehicle_state["vehicles"]:
            if v["status"] == "STOPPED":
                continue

            force_decision = None # Reset forced decision for this tick
            # AUTO-PILOT: If IDLE or COMPLETED, pick a new random destination
            if v["status"] in ["IDLE", "COMPLETED"]:
                while True:
                    rx, ry = random.randint(0, 19), random.randint(0, 19)
                    if (rx, ry) not in OBSTACLES and (rx, ry) not in NETWORK_HOLES and [rx, ry] != v["position"]:
                        v["destination"] = [rx, ry]
                        v["status"] = "MOVING"
                        v["path"] = [] # Trigger pathfinding
                        v["log"].append(f"Auto-Pilot: Navigating to {v['destination']}")
                        break
            
            # battery drain
            if random.randint(0, 8) == 0: # Drain much slower (1 in 9 ticks)
                v["battery"] = max(0, v["battery"] - 1)
            
            # Real-time Road Traffic Analysis
            if random.randint(0, 15) == 0:
                v["log"].append("Analyzing Real-time Traffic: FLOW NORMAL")

            if v["battery"] == 0:
                v["status"] = "FAILED"
                v["log"].append("CRITICAL: Battery Dead")
                continue

            # Stop if low battery detected
            if v["battery"] <= 15:
                v["status"] = "STOPPED"
                pos = v["position"]
                nearest = min(RECHARGE_STATIONS, key=lambda s: abs(s[0]-pos[0]) + abs(s[1]-pos[1]))
                v["log"].append(f"STOPPED: Low Battery. Nearest Recharge: {nearest}")
                continue

            # Check for traffic on current path
            # Collect all dynamic obstacle positions
            dynamic_pos = current_traffic_pos + \
                          [tuple(h["position"]) for h in vehicle_state["humans"]] + \
                          [tuple(a["position"]) for a in vehicle_state["animals"]] + \
                          [tuple(b["position"]) for b in vehicle_state["bikes"]]

            path_blocked = False
            obstacle_type = ""
            
            if v["path"] and tuple(v["path"][0]) in dynamic_pos:
                path_blocked = True
                # Identify what blocked it
                next_pos = tuple(v["path"][0])
                if next_pos in [tuple(h["position"]) for h in vehicle_state["humans"]]: obstacle_type = "HUMAN"
                elif next_pos in [tuple(a["position"]) for a in vehicle_state["animals"]]: obstacle_type = "ANIMAL"
                elif next_pos in [tuple(b["position"]) for b in vehicle_state["bikes"]]: obstacle_type = "BIKE"
                else: obstacle_type = "TRAFFIC"

            # Check for Speed Breaker
            if v["path"] and tuple(v["path"][0]) in vehicle_state["speed_breakers"]:
                v["log"].append("Sensor: Speed Breaker Detected. Slowing down...")
                v["wait_ticks"] += 1 # Add extra delay
            
            # 5G Cooperative Perception Injection
            # If in 5G-EDGE mode, we include predicted obstacles in pathfinding
            pathfinding_obstacles = list(dynamic_pos)
            if v["control_mode"] == "5G-EDGE":
                pathfinding_obstacles.extend(vehicle_state["predicted_obstacles"])

            # Calculate Path if empty or destination changed
            if (not v["path"] and v["position"] != v["destination"]) or path_blocked:
                v["path"] = find_shortest_path(v["position"], v["destination"], pathfinding_obstacles)
                if not v["path"]:
                    if path_blocked: 
                        v["log"].append(f"Sensor: {obstacle_type} Detected! Emergency Braking...")
                        v["decision"] = "OBSTACLE_DETECTED"
                        v["status"] = "BRAKING"
                        continue # Stop moving
                    v["log"].append("ALERT: No path to destination!")
                    v["status"] = "IDLE"
                    v["destination"] = v["position"] # Reset destination to stop infinite calculation loop
                else:
                    v["log"].append("Sensor: Path Calculated")
                    v["log"].append(f"Route: {v['path'][:3]}... ({len(v['path'])} steps)")
                    if len(v["path"]) > (abs(v["position"][0] - v["destination"][0]) + abs(v["position"][1] - v["destination"][1])):
                        v["log"].append("Sensor: Obstacles ahead, taking diversion")
                        v["is_diverting"] = True
                    elif path_blocked:
                        v["log"].append(f"Sensor: {obstacle_type} Detected! Rerouting...")
                        v["decision"] = "TURNING"
                        force_decision = "TURNING"
                    else:
                        v["is_diverting"] = False
            
            # Network Zone Logic (5G Control / Alternate Technique)
            if tuple(v["position"]) in NETWORK_HOLES:
                v["network"] = "DEAD"
                v["control_mode"] = "5G-EDGE" # Switch to alternate technique
                v["latency"] = 1 # Ultra-low latency (local processing)
                v["decision"] = "NORMAL_SPEED" # Continue moving autonomously
                
                if not v["log"] or "Switched to 5G Edge" not in v["log"][-1]:
                    v["log"].append("ALERT: Network Lost. Switched to 5G Edge.")
            else:
                v["control_mode"] = "CLOUD"
                v["latency"] = random.randint(20, 50) # Normal cloud latency

            # Move along path
            if v["path"]:
                # Peek at next step to detect turns before moving
                next_step = v["path"][0]
                
                # TURN DETECTION LOGIC
                dx = next_step[0] - v["position"][0]
                dy = next_step[1] - v["position"][1]
                curr_dir = (dx, dy)
                
                # BRAKING LOGIC: If waiting, skip this turn (slow down)
                if v["wait_ticks"] > 0:
                    v["wait_ticks"] -= 1
                    v["status"] = "BRAKING"
                    v["decision"] = "TURNING" # Visualize turning/braking
                    continue

                if v["last_dir"] != (0, 0) and v["last_dir"] != curr_dir:
                    # Determine turn type
                    prev_dx, prev_dy = v["last_dir"]
                    
                    # Apply Brakes on Turn
                    v["wait_ticks"] = 1 # Wait 1 tick
                    v["status"] = "BRAKING"
                    v["decision"] = "TURNING" # Visualize turning
                    v["log"].append("Action: Braking for Turn")

                    # Cross product to find left/right
                    cross = prev_dx * dy - prev_dy * dx
                    if cross > 0:
                        v["log"].append("Instruction: Turning Right")
                    elif cross < 0:
                        v["log"].append("Instruction: Turning Left")
                    
                    # Check for U-Turn
                    if prev_dx == -dx and prev_dy == -dy:
                        v["log"].append("Instruction: U-Turn Detected")
                    
                    v["last_dir"] = curr_dir
                    continue # Don't move this tick, just brake
                
                v["status"] = "MOVING"
                
                # Advanced Decision Logic
                is_net_avoidance = False
                if v["is_diverting"]:
                    # Check if avoiding network holes (heuristic: hole is between pos and dest)
                    min_x, max_x = min(v["position"][0], v["destination"][0]), max(v["position"][0], v["destination"][0])
                    min_y, max_y = min(v["position"][1], v["destination"][1]), max(v["position"][1], v["destination"][1])
                    for hole in NETWORK_HOLES:
                        if min_x <= hole[0] <= max_x and min_y <= hole[1] <= max_y:
                            is_net_avoidance = True
                            break
                
                if force_decision:
                    v["decision"] = force_decision
                elif is_net_avoidance:
                    v["decision"] = "NET_REROUTE"
                elif v["is_diverting"]:
                    v["decision"] = "DIVERTING"
                elif v["decision"] == "OBSTACLE_DETECTED":
                    pass # Keep existing decision
                elif v["status"] == "BRAKING":
                     v["decision"] = "BRAKING"
                elif v["risk"] == "HIGH" or v["battery"] < 30:
                    v["decision"] = "SLOW_SPEED"
                elif v["battery"] > 70:
                    v["decision"] = "HIGH_SPEED"
                else:
                    v["decision"] = "NORMAL_SPEED"

                v["path"].pop(0) # Actually move
                v["last_dir"] = curr_dir
                v["history"].append(list(v["position"])) # Save current position to history
                v["position"] = list(next_step)
            
            if v["position"] == v["destination"]:
                v["status"] = "COMPLETED"
                v["log"].append("Sensor: Destination Reached")
                continue

            # Signal Logic
            if tuple(v["position"]) not in NETWORK_HOLES:
                v["network"] = "GOOD"
                v["signal_strength"] = 100
            else:
                v["signal_strength"] = 0
                # Network is already set to DEAD above

            if v["signal_strength"] < 40 and v["network"] != "DEAD":
                v["network"] = "WEAK"
                if len(v["log"]) == 0 or "Weak Signal" not in v["log"][-1]:
                    v["log"].append("ALERT: Weak Signal Detected")

            # Risk Calculation (High Obstacle Density)
            pos = tuple(v["position"])
            nearby_obs = sum(1 for z in OBSTACLES if abs(pos[0]-z[0]) <= 2 and abs(pos[1]-z[1]) <= 2)
            if nearby_obs >= 3:
                v["risk"] = "HIGH"
            else:
                v["risk"] = "LOW"

            # Low Battery Warning
            if v["battery"] <= 20 and v["battery"] > 0 and v["battery"] % 5 == 0:
                 v["log"].append("WARNING: Low Battery")

        time.sleep(1)


def start_simulation():
    thread = threading.Thread(target=simulation_loop)
    thread.daemon = True
    thread.start()
