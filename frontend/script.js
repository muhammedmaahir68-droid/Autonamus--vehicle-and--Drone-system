const GRID_SIZE = 20;
const CELL_SIZE = 40; // 800px / 20
let OBSTACLES = [];
let NETWORK_HOLES = [];

function drawGlowingRect(ctx, x, y, color, label, icon) {
    const px = x * CELL_SIZE;
    const py = y * CELL_SIZE;

    // Glow Effect
    ctx.shadowBlur = 20;
    ctx.shadowColor = color;
    ctx.fillStyle = color;
    ctx.globalAlpha = 0.2;
    ctx.fillRect(px, py, CELL_SIZE, CELL_SIZE);
    ctx.globalAlpha = 1.0;

    // Border
    ctx.strokeStyle = color;
    ctx.lineWidth = 2;
    ctx.strokeRect(px, py, CELL_SIZE, CELL_SIZE);

    // Inner Detail (Tech Lines)
    ctx.beginPath();
    ctx.moveTo(px, py); ctx.lineTo(px + 10, py);
    ctx.moveTo(px, py); ctx.lineTo(px, py + 10);
    ctx.moveTo(px + CELL_SIZE, py + CELL_SIZE); ctx.lineTo(px + CELL_SIZE - 10, py + CELL_SIZE);
    ctx.moveTo(px + CELL_SIZE, py + CELL_SIZE); ctx.lineTo(px + CELL_SIZE, py + CELL_SIZE - 10);
    ctx.stroke();

    // Icon/Label
    ctx.fillStyle = "#ffffff";
    ctx.font = "bold 14px 'Orbitron'";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    if (icon) ctx.fillText(icon, px + CELL_SIZE/2, py + CELL_SIZE/2);
    
    if (label) {
        ctx.font = "10px 'Roboto'";
        ctx.fillStyle = color;
        ctx.fillText(label, px + CELL_SIZE/2, py - 8);
    }

    ctx.shadowBlur = 0;
}

function drawRoad(ctx, x, y) {
    const px = x * CELL_SIZE;
    const py = y * CELL_SIZE;
    
    ctx.strokeStyle = "rgba(0, 243, 255, 0.05)";
    ctx.lineWidth = 1;
    ctx.strokeRect(px, py, CELL_SIZE, CELL_SIZE);

    // Road Markings
    ctx.fillStyle = "rgba(0, 243, 255, 0.1)";
    ctx.fillRect(px + CELL_SIZE/2 - 2, py + CELL_SIZE/2 - 8, 4, 16);
    ctx.fillRect(px + CELL_SIZE/2 - 8, py + CELL_SIZE/2 - 2, 16, 4);
}

function renderCanvas(state) {
    const canvas = document.getElementById('sim-canvas');
    const ctx = canvas.getContext('2d');
    
    // Clear Canvas
    // Create a gradient background for "High End" look
    const gradient = ctx.createRadialGradient(400, 400, 100, 400, 400, 800);
    gradient.addColorStop(0, "#0a1a2a");
    gradient.addColorStop(1, "#000000");
    ctx.fillStyle = gradient;
    ctx.fillRect(0, 0, canvas.width, canvas.height);

    // Draw Grid/Roads
    for (let x=0; x<GRID_SIZE; x++) for(let y=0; y<GRID_SIZE; y++) drawRoad(ctx, x, y);

    // Draw Static Elements
    OBSTACLES.forEach(o => {
        // 3D Block Effect
        const px = o[0] * CELL_SIZE;
        const py = o[1] * CELL_SIZE;
        ctx.fillStyle = "#222";
        ctx.fillRect(px, py, CELL_SIZE, CELL_SIZE);
        ctx.strokeStyle = "#444";
        ctx.strokeRect(px, py, CELL_SIZE, CELL_SIZE);
        
        // Top Highlight
        ctx.fillStyle = "#333";
        ctx.fillRect(px+2, py+2, CELL_SIZE-4, CELL_SIZE-4);
    });

    NETWORK_HOLES.forEach(h => {
        const px = h[0] * CELL_SIZE;
        const py = h[1] * CELL_SIZE;
        ctx.fillStyle = "rgba(255, 0, 0, 0.15)";
        ctx.fillRect(px, py, CELL_SIZE, CELL_SIZE);
        // Warning Pattern
        ctx.strokeStyle = "rgba(255, 0, 0, 0.3)";
        ctx.beginPath(); ctx.moveTo(px, py); ctx.lineTo(px+CELL_SIZE, py+CELL_SIZE); ctx.stroke();
    });
    
    if (state.speed_breakers) {
        state.speed_breakers.forEach(sb => {
            ctx.fillStyle = "#ffff00";
            // Striped Pattern
            for(let i=0; i<CELL_SIZE; i+=10) ctx.fillRect(sb[0] * CELL_SIZE + i, sb[1] * CELL_SIZE + 10, 5, 20);
        });
    }

    // Draw Dynamic Entities
    if (state.traffic) state.traffic.forEach(t => drawGlowingRect(ctx, t.position[0], t.position[1], "#ffff00", "TRAFFIC", "🚌"));
    
    if (state.humans) state.humans.forEach(h => drawGlowingRect(ctx, h.position[0], h.position[1], "#ff00ff", "HUMAN", "🚶"));
    
    if (state.animals) state.animals.forEach(a => drawGlowingRect(ctx, a.position[0], a.position[1], "#ffaa00", "ANIMAL", "🐕"));
    
    if (state.bikes) state.bikes.forEach(b => drawGlowingRect(ctx, b.position[0], b.position[1], "#00ffaa", "BIKE", "🚴"));

    if (state.predicted_obstacles) state.predicted_obstacles.forEach(p => drawGlowingRect(ctx, p[0], p[1], "#00ffaa", "V2X PREDICT", "📡"));

    // Draw Ego Vehicle
    state.vehicles.forEach(v => {
        // Destination
        drawGlowingRect(ctx, v.destination[0], v.destination[1], "#ffffff", "TARGET", "🎯");

        // Vehicle
        drawGlowingRect(ctx, v.position[0], v.position[1], "#00f3ff", "EGO VEHICLE", "🚗");
        
        // Draw Path Line
        if (v.path && v.path.length > 0) {
            ctx.strokeStyle = "rgba(0, 243, 255, 0.5)";
            ctx.lineWidth = 2;
            ctx.setLineDash([5, 5]);
            ctx.beginPath();
            ctx.moveTo(v.position[0] * CELL_SIZE + CELL_SIZE/2, v.position[1] * CELL_SIZE + CELL_SIZE/2);
            v.path.forEach(p => ctx.lineTo(p[0] * CELL_SIZE + CELL_SIZE/2, p[1] * CELL_SIZE + CELL_SIZE/2));
            ctx.stroke();
            ctx.setLineDash([]);
        }
    });
}

function startMission() {
    fetch('/start', { method: 'POST' })
        .then(res => res.json())
        .then(data => console.log(data.message));
}

function stopMission() {
    fetch('/stop', { method: 'POST' })
        .then(res => res.json())
        .then(data => console.log(data.message));
}

function fetchState() {
    fetch('/state')
        .then(response => response.json())
        .then(data => {
            if (!data.vehicle_state.vehicles) return;
            
            // Sync Map Data once
            if (OBSTACLES.length === 0 && data.obstacles) {
                OBSTACLES = data.obstacles;
                NETWORK_HOLES = data.network_holes;
                document.getElementById('obs-count').innerText = OBSTACLES.length;
            }
            
            // Get Selected Vehicle Data
            const v = data.vehicle_state.vehicles[0]; // Only 1 vehicle now

            // Update Battery
            const batFill = document.getElementById('battery-fill');
            const batText = document.getElementById('battery-text');
            batFill.style.width = v.battery + '%';
            batText.innerText = v.battery + '%';
            if(v.battery < 20) batFill.style.background = '#ff0000';
            else batFill.style.background = '#00f3ff';

            // Update Latency & Position & Control
            document.getElementById('latency-text').innerText = v.latency + ' ms';
            document.getElementById('vehicle-pos').innerText = `[${v.position[0]}, ${v.position[1]}]`;
            
            const ctrlMode = document.getElementById('control-mode');
            ctrlMode.innerText = v.control_mode;
            ctrlMode.style.color = v.control_mode === '5G-EDGE' ? '#e67e22' : '#2980b9';

            // Update Network
            const netInd = document.getElementById('network-indicator');
            netInd.innerText = v.network;
            netInd.className = 'signal-box ' + v.network;

            // Alert Logic
            const alertBox = document.getElementById('alert-box');
            if (v.network === 'DEAD') {
                alertBox.className = 'alert-visible';
                alertBox.innerText = "⚠️ 5G EDGE CONTROL ACTIVE";
            } else {
                alertBox.className = 'alert-hidden';
            }

            // Update Decision State
            const decisionBox = document.getElementById('decision-text');
            decisionBox.innerText = v.decision;
            decisionBox.className = 'decision-box ' + v.decision;

            // Update Timeline
            const timeline = document.getElementById('timeline-bar');
            if (v.decision === 'NORMAL_SPEED') {
                timeline.style.width = '40%';
                timeline.style.backgroundColor = '#27ae60';
            } else if (v.decision === 'HIGH_SPEED') {
                timeline.style.width = '20%';
                timeline.style.backgroundColor = '#2980b9';
            } else if (v.decision === 'SLOW_SPEED') {
                timeline.style.width = '60%';
                timeline.style.backgroundColor = '#f39c12';
            } else if (v.decision === 'NET_REROUTE') {
                timeline.style.width = '70%';
                timeline.style.backgroundColor = '#16a085';
            } else if (v.decision === 'PAUSE') {
                timeline.style.width = '100%';
                timeline.style.backgroundColor = '#c0392b';
            } else if (v.decision === 'TURNING') {
                timeline.style.width = '50%';
                timeline.style.backgroundColor = '#8e44ad';
            } else if (v.decision === 'DIVERTING') {
                timeline.style.width = '75%';
                timeline.style.backgroundColor = '#d35400';
            } else if (v.decision === 'BRAKING') {
                timeline.style.width = '10%';
                timeline.style.backgroundColor = '#e74c3c';
            } else if (v.decision === 'STOPPED') {
                timeline.style.width = '0%';
                timeline.style.backgroundColor = '#c0392b';
            } else if (v.decision === 'OBSTACLE_DETECTED') {
                timeline.style.width = '100%';
                timeline.style.backgroundColor = '#ff0000';
            } else if (v.decision === 'OBSTACLE_DETECTED') {
                timeline.style.width = '100%';
                timeline.style.backgroundColor = '#ff0000';
            }

            // Update Map
            renderCanvas(data.vehicle_state);

            // Update Logs
            const logList = document.getElementById('log-list');
            logList.innerHTML = '';
            // Show logs for selected vehicle
            v.log.slice().reverse().forEach(log => {
                const li = document.createElement('li');
                li.innerText = `> ${log}`;
                logList.appendChild(li);
            });
        })
        .catch(err => console.error("Connection Error:", err));
}

// Initialize
window.onload = () => {
    setInterval(fetchState, 500); // Poll every 500ms
};