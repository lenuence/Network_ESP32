const ledState = document.getElementById("led-state");
const touchCount = document.getElementById("touch-count");
const clientsBody = document.getElementById("clients-body");
const connectionStatus = document.getElementById("connection-status");
const clientsStatus = document.getElementById("clients-status");
const powerOn = document.getElementById("power-on");
const powerOff = document.getElementById("power-off");

let connected = false;
let forbidden = false;
let commandPending = false;
let revision = 0;

function updateButtons() {
    powerOn.disabled = powerOff.disabled = !connected || forbidden || commandPending;
}

function showMessage(element, message, error = false) {
    element.textContent = message;
    element.dataset.state = error ? "error" : "ok";
}

function validLed(value) {
    return value === "on" || value === "off";
}

function renderStatus(status) {
    if (!status || !validLed(status.led) ||
        !Number.isInteger(status.touches) || status.touches < 0) {
        throw new Error("Invalid status response");
    }
    ledState.textContent = status.led.toUpperCase();
    touchCount.textContent = status.touches;
}

function renderClients(clients) {
    if (!Array.isArray(clients) || clients.some(client =>
        !client || typeof client.mac !== "string" ||
        typeof client.ip !== "string" || typeof client.allowed !== "boolean")) {
        throw new Error("Invalid clients response");
    }
    clientsBody.replaceChildren();
    for (const client of clients) {
        const row = document.createElement("tr");
        for (const value of [client.mac, client.ip, client.allowed ? "Allowed" : "Denied"]) {
            const cell = document.createElement("td");
            cell.textContent = value;
            row.appendChild(cell);
        }
        clientsBody.appendChild(row);
    }
    showMessage(clientsStatus, clients.length ? "" : "No connected devices.");
}

async function requestJson(path, options = {}) {
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 3000);
    try {
        const response = await fetch(path, {
            ...options,
            cache: "no-store",
            signal: controller.signal
        });
        if (!response.ok) {
            const error = new Error(`HTTP ${response.status}`);
            error.status = response.status;
            throw error;
        }
        return await response.json();
    } finally {
        clearTimeout(timeout);
    }
}

function denyAccess() {
    forbidden = true;
    connected = false;
    ledState.textContent = "Unknown";
    touchCount.textContent = "--";
    clientsBody.replaceChildren();
    showMessage(connectionStatus, "Access denied. Register this device, then reload the page.", true);
    showMessage(clientsStatus, "Access denied.", true);
    updateButtons();
}

async function pollStatus() {
    const startedRevision = revision;
    try {
        if (!commandPending) {
            const status = await requestJson("/api/status");
            // Ignore reads started before a newer LED command.
            if (!forbidden && !commandPending && startedRevision === revision) {
                renderStatus(status);
                connected = true;
                showMessage(connectionStatus, "Connected to ESP32");
            }
        }
    } catch (error) {
        if (error.status === 403) {
            denyAccess();
        } else if (!forbidden && !commandPending && startedRevision === revision) {
            connected = false;
            ledState.textContent = "Unknown";
            touchCount.textContent = "--";
            showMessage(connectionStatus, "Connection lost. Retrying...", true);
        }
    } finally {
        updateButtons();
        if (!forbidden) setTimeout(pollStatus, 500);
    }
}

async function pollClients() {
    try {
        const clients = await requestJson("/api/clients");
        if (!forbidden) renderClients(clients);
    } catch (error) {
        if (error.status === 403) {
            denyAccess();
        } else if (!forbidden) {
            clientsBody.replaceChildren();
            showMessage(clientsStatus, "Device list unavailable. Retrying...", true);
        }
    } finally {
        if (!forbidden) setTimeout(pollClients, 3000);
    }
}

async function setLed(state) {
    if (!connected || forbidden || commandPending) return;
    commandPending = true;
    revision += 1;
    updateButtons();
    showMessage(connectionStatus, "Updating LED...");
    try {
        const result = await requestJson("/api/led", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ state })
        });
        if (!result || !validLed(result.led)) throw new Error("Invalid LED response");
        if (!forbidden) {
            ledState.textContent = result.led.toUpperCase();
            showMessage(connectionStatus, "Connected to ESP32");
        }
    } catch (error) {
        if (error.status === 403) {
            denyAccess();
        } else if (!forbidden) {
            connected = false;
            ledState.textContent = "Unknown";
            showMessage(connectionStatus, "LED update failed. Checking device state...", true);
        }
    } finally {
        revision += 1;
        commandPending = false;
        updateButtons();
    }
}

powerOn.addEventListener("click", () => setLed("on"));
powerOff.addEventListener("click", () => setLed("off"));
pollStatus();
pollClients();
