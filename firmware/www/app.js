const ledState = document.getElementById("led-state");
const touchCount = document.getElementById("touch-count");
const clientsBody = document.getElementById("clients-body");
const connectionStatus = document.getElementById("connection-status");

const powerOn = document.getElementById("power-on");
const powerOff = document.getElementById("power-off");


function renderStatus(status) {
    ledState.textContent = status.led.toUpperCase();
    touchCount.textContent = status.touches;
}


function renderClients(clients) {
    // Replace old rows so refreshing the device list does not duplicate them.
    clientsBody.replaceChildren();

    for (const client of clients) {
        const row = document.createElement("tr");
        const values = [
            client.mac,
            client.ip,
            client.allowed ? "Allowed" : "Denied"
        ];

        for (const value of values) {
            const cell = document.createElement("td");
            cell.textContent = value;
            row.appendChild(cell);
        }

        clientsBody.appendChild(row);
    }
}


function showConnectionStatus(message) {
    connectionStatus.textContent = message;
}


// Temporary preview data. Replace with API responses during integration.
const sampleStatus = {
    led: "off",
    touches: 3
};

const sampleClients = [
    {
        mac: "aa:bb:cc:dd:ee:ff",
        ip: "192.168.4.2",
        allowed: true
    },
    {
        mac: "11:22:33:44:55:66",
        ip: "192.168.4.3",
        allowed: false
    }
];


powerOn.addEventListener("click", function () {
    sampleStatus.led = "on";
    renderStatus(sampleStatus);
});

powerOff.addEventListener("click", function () {
    sampleStatus.led = "off";
    renderStatus(sampleStatus);
});


renderStatus(sampleStatus);
renderClients(sampleClients);
showConnectionStatus("Preview: sample data; buttons change this page only.");
