
const API_BASE = "http://127.0.0.1:8000";

const RECORD_ID = "HL-7CC97A259945";

const $ = (id) => document.getElementById(id);

const riskColors = {
    GREEN: "green",
    AMBER: "amber",
    RED: "red"
};

function formatHour(timestamp) {
    return timestamp.split("T")[1].slice(0, 5);
}

function renderTimeline(records) {
    const chart = $("timelineChart");

    if (!records || records.length === 0) {
        chart.innerHTML =
            '<div class="chart-empty">No hourly records available.</div>';
        return;
    }

    chart.innerHTML = records.map((record) => {
        const risk = record.risk_level;
        const colorClass = riskColors[risk] || "green";

        return `
            <div class="timeline-column" title="${risk} · ${record.estimated_wet_bulb}°C">
                <div
                    class="timeline-bar ${colorClass}-bar"
                    style="height: ${Math.max(65, Number(record.estimated_wet_bulb) * 4)}px"
                ></div>
                <small>${formatHour(record.time)}</small>
            </div>
        `;
    }).join("");

    $("timelineTotal").textContent = records.length;
}

function renderShift(evidence) {
    const shift = evidence.shift_log;
    const records = shift.hourly_records || [];

    $("loggedHours").textContent = shift.logged_hours;
    $("riskyHours").textContent = shift.risky_hours;

    $("greenHours").textContent = shift.green_hours;
    $("amberHours").textContent = shift.amber_hours;
    $("redHours").textContent = shift.red_hours;

    $("shiftRiskyHours").innerHTML =
        `${shift.risky_hours} <small>/ ${shift.logged_hours} hours</small>`;

    if (records.length > 0) {
        const latest = records[records.length - 1];

        $("wetBulbValue").innerHTML =
            `${latest.estimated_wet_bulb}<small>°C</small>`;
    }

    renderTimeline(records);
}

async function loadEvidence() {
    try {
        const response = await fetch(`../evidence/${RECORD_ID}.json`);

        if (!response.ok) {
            throw new Error("Evidence JSON could not be loaded.");
        }

        const evidence = await response.json();

        renderShift(evidence);

        $("recordCount").textContent = "01";
        $("recordId").value = evidence.record_id;

    } catch (error) {
        console.error("Dashboard data error:", error);

        $("timelineChart").innerHTML =
            '<div class="chart-empty">Could not load evidence data. Open the dashboard using the local web server.</div>';
    }
}

async function verifyRecord(recordId) {
    const resultBox = $("verifyResult");
    const button = $("verifyButton");

    button.disabled = true;
    button.textContent = "Checking...";
    resultBox.className = "verify-result";
    resultBox.textContent = "Checking evidence integrity...";

    try {
        const response = await fetch(
            `${API_BASE}/verify/${encodeURIComponent(recordId)}`
        );

        const result = await response.json();

        if (result.status === "VALID") {
            resultBox.className = "verify-result success";
            resultBox.textContent =
                "✓ VERIFIED — Evidence matches its stored reference hash.";
        } else if (result.status === "TAMPERED") {
            resultBox.className = "verify-result error";
            resultBox.textContent =
                "✕ TAMPERED — Evidence does not match its stored reference hash.";
        } else {
            resultBox.className = "verify-result error";
            resultBox.textContent =
                result.message || "Verification could not be completed.";
        }

    } catch (error) {
        console.error("Verification error:", error);

        resultBox.className = "verify-result error";
        resultBox.textContent =
            "Unable to reach ProofCheck API. Make sure the backend is running.";
    } finally {
        button.disabled = false;
        button.innerHTML = 'Verify record <span>→</span>';
    }
}

$("verifyForm").addEventListener("submit", (event) => {
    event.preventDefault();

    const recordId = $("recordId").value.trim();

    if (!/^HL-[A-Z0-9-]+$/.test(recordId)) {
        $("verifyResult").className = "verify-result error";
        $("verifyResult").textContent = "Enter a valid evidence record ID.";
        return;
    }

    verifyRecord(recordId);
});

loadEvidence();
