function fetchState() {
    fetch("/state")
        .then(response => response.json())
        .then(data => {
            document.getElementById("pos").innerText = data.position;
            document.getElementById("battery").innerText = data.battery;
            document.getElementById("network").innerText = data.network;
            document.getElementById("latency").innerText = data.latency;
            document.getElementById("status").innerText = data.status;
            document.getElementById("log").innerText = data.log.join("\n");
        })
        .catch(error => {
            console.error("Error fetching state:", error);
        });
}

function startMission() {
    fetch("/start", { method: "POST" })
        .then(() => {
            console.log("Mission started");
        })
        .catch(error => {
            console.error("Error starting mission:", error);
        });
}

// fetch state every second
setInterval(fetchState, 1000);

// initial fetch when page loads
fetchState();
