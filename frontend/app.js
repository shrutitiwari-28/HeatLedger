
const API_BASE = window.location.origin;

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

// HeatLedger Demo Scenario Controls
(() => {
    const timeline = document.getElementById("timelineChart");
    if (!timeline) return;

    const panel = document.createElement("section");
    panel.className = "demo-panel";
    panel.innerHTML = `
        <div class="demo-heading">
            <div>
                <span class="demo-eyebrow">SCENARIO CONTROL</span>
                <h2>Explore a historical hot day</h2>
                <p>Replay real Open-Meteo historical weather data for Pune.</p>
            </div>
            <span class="demo-date">23 MAY 2026</span>
        </div>

        <div class="demo-controls">
            <label class="demo-event-label" for="workerEvent">
                Worker-reported event
                <span>Optional · self-reported</span>
            </label>
            <input
                id="workerEvent"
                type="text"
                maxlength="500"
                placeholder="e.g. Rest break taken from 1:00 PM to 1:30 PM"
            >
            <button id="generateDemo" type="button">
                Generate demo record <span>→</span>
            </button>
        </div>

        <p id="demoStatus" class="demo-status" aria-live="polite">
            Historical replay is ready to generate.
        </p>

        <div id="demoArtifacts" class="demo-artifacts" hidden></div>
    `;

    timeline.parentElement.insertBefore(panel, timeline);

    const button = document.getElementById("generateDemo");
    const status = document.getElementById("demoStatus");
    const artifacts = document.getElementById("demoArtifacts");

    button.addEventListener("click", async () => {
        button.disabled = true;
        button.textContent = "Generating...";
        status.textContent = "Fetching historical weather data...";
        artifacts.hidden = true;

        try {
            const response = await fetch(`${API_BASE}/generate-demo`, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    worker_event: document.getElementById("workerEvent").value.trim()
                })
            });

            const result = await response.json();

            if (!response.ok) {
                throw new Error(result.detail || "Demo generation failed.");
            }

            const evidenceResponse = await fetch(result.json_url);

            if (!evidenceResponse.ok) {
                throw new Error("Generated evidence could not be loaded.");
            }

            const evidence = await evidenceResponse.json();

            renderShift(evidence);

            document.getElementById("recordId").value = result.record_id;
            document.getElementById("recordCount").textContent = "02";

            artifacts.hidden = false;
            
artifacts.innerHTML = `
    <div class="demo-result-summary">
        <span>LATEST GENERATED EVIDENCE RECORD</span>
        <strong>${result.record_id}</strong>
        <p>Historical replay · ${result.replay_date}</p>
        <p>${result.shift_summary.risky_hours} risky hours ·
        ${result.shift_summary.amber_hours} AMBER ·
        ${result.shift_summary.green_hours} GREEN</p>
    </div>

    <div class="demo-hash">
        <span>SHA-256 INTEGRITY HASH</span>
        <code>${result.sha256}</code>
    </div>

    <div class="demo-downloads">
        <a href="${result.pdf_url}" target="_blank" rel="noopener">Open evidence PDF ↗</a>
        <a href="${result.json_url}" target="_blank" rel="noopener">View JSON ↗</a>
        <a href="${result.qr_url}" target="_blank" rel="noopener">Open QR code ↗</a>
    </div>
`;

            status.textContent =
                "Historical replay generated successfully · 23 May 2026";

        } catch (error) {
            status.textContent = error.message;
            console.error("Demo generation error:", error);
        } finally {
            button.disabled = false;
            button.innerHTML = 'Generate demo record <span>→</span>';
        }
    });
})();


.demo-hash {
    margin-top: 18px;
    padding: 14px;
    background: #e9e9e0;
    border-radius: 7px;
}

.demo-hash span {
    display: block;
    margin-bottom: 8px;
    color: #74796d;
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 1px;
}

.demo-hash code {
    display: block;
    overflow-wrap: anywhere;
    color: #30382d;
    font-size: 11px;
    line-height: 1.7;
}
