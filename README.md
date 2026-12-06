# HeatLedger ☀️
### Workplace Heat Exposure Intelligence & Tamper-Evident Evidence

**Make exposure visible. Keep evidence.**

[![Live Demo](https://img.shields.io/badge/Live-Demo-16a34a)](https://heatledger-n2l3.onrender.com/)
[![Backend](https://img.shields.io/badge/Backend-FastAPI-009688)](https://fastapi.tiangolo.com/)
[![Language](https://img.shields.io/badge/Python-3.13-blue)](https://www.python.org/)

**HeatLedger** is a workplace heat-exposure monitoring and evidence documentation prototype. It transforms hourly environmental weather observations into estimated heat-risk records, organises exposure data into shift-based reports, and provides cryptographic integrity verification.

The platform combines environmental data, heat-risk estimation, structured documentation, SHA-256 hashing, and QR-based verification to make workplace heat exposure more visible and its supporting records easier to verify.

---

## 1. The Problem

Workers in outdoor and high-temperature environments face potential heat-related health risks. However, exposure information is not always consistently documented or readily verifiable.

This creates several challenges:

- Limited visibility into changing environmental conditions during working hours.
- Difficulty maintaining structured, hour-by-hour exposure records.
- Lack of easily accessible supporting documentation.
- Difficulty establishing whether a previously generated evidence record has been modified.

## 2. Our Solution

HeatLedger provides a unified workflow for monitoring, documenting, and verifying workplace heat-exposure information.

It collects environmental observations, estimates wet-bulb temperature, classifies exposure into prototype screening categories, and generates structured shift evidence.

Each evidence record receives a SHA-256 integrity hash and a QR code that links to its verification page.

The goal is not simply to display temperature data, but to create a traceable documentation workflow around it.

---

## 3. Key Features

| Feature | Description |
|---|---|
| Weather integration | Retrieves hourly environmental observations using Open-Meteo |
| Wet-bulb estimation | Uses the Stull approximation to estimate wet-bulb temperature |
| Risk classification | Groups observations into GREEN, AMBER, and RED prototype categories |
| Exposure timeline | Displays hourly exposure information across a selected shift |
| Shift documentation | Organises exposure information into structured records |
| Evidence generation | Produces downloadable PDF and JSON reports |
| Integrity verification | Uses SHA-256 hashes to identify changes to evidence |
| QR verification | Provides a scannable link to the record verification page |
| ProofCheck | Allows users to check the integrity status of an evidence record |

---

## 📸 Application Preview

### Dashboard
The HeatLedger dashboard provides an overview of estimated heat exposure, hourly risk classifications, and shift summaries.

<img width="1124" height="632" alt="image" src="https://github.com/user-attachments/assets/afa2584b-665d-445b-84ce-80d420ec78b6" />

### ProofCheck — Evidence Verification
Evidence records can be checked using SHA-256 integrity verification.

<img width="899" height="182" alt="image" src="https://github.com/user-attachments/assets/006159a6-ad87-44f4-aaba-88afac19cc06" />

### Generated Evidence Report
Each generated record includes structured evidence and supporting documentation.

<img width="865" height="212" alt="image" src="https://github.com/user-attachments/assets/6be2aac5-98ca-4cf2-9698-9423ed25ac39" />

### QR-Based Verification
Scan the generated QR code to access the corresponding evidence verification page.

<img width="338" height="333" alt="image" src="https://github.com/user-attachments/assets/9eda2c01-edbc-48fa-80df-679ea56a6e47" />

---
## 4. How It Works

The HeatLedger workflow consists of seven stages:

1. **Data Collection:** Hourly environmental observations are retrieved through the Open-Meteo API.
2. **Heat Estimation:** The Stull approximation is used to estimate wet-bulb temperature from relevant weather inputs.
3. **Risk Classification:** Estimated values are assigned prototype GREEN, AMBER, or RED screening categories.
4. **Shift Analysis:** Hourly observations are organised into a shift timeline and summary.
5. **Evidence Creation:** HeatLedger generates structured JSON evidence and a downloadable PDF report.
6. **Hash Generation:** A SHA-256 hash is calculated for the generated evidence and stored as a reference.
7. **Verification:** ProofCheck recalculates the hash and compares it with the stored reference. QR codes provide direct access to the verification page.

---

## 5. System Architecture

```mermaid
flowchart TD
    A[Open-Meteo API] --> B[FastAPI Backend]
    B --> C[Weather Data Processing]
    C --> D[Stull Wet-Bulb Estimation]
    D --> E[Risk Classification]
    E --> F[Shift Exposure Records]
    F --> G[Evidence Generation]
    G --> H[JSON and PDF Reports]
    G --> I[SHA-256 Hash]
    I --> J[Reference Hash Storage]
    G --> K[QR Code Generation]
    K --> L[Verification Page]
    L --> M[ProofCheck API]
    M --> N[Recalculate SHA-256]
    J --> O[Integrity Comparison]
    N --> O
    O --> P[VALID / TAMPERED / NOT FOUND]
```

### Architecture Components

- **Frontend:** Presents the dashboard, exposure timeline, shift summary, and ProofCheck interface.
- **Backend:** FastAPI handles weather processing, evidence generation, file delivery, and verification endpoints.
- **External Data:** Open-Meteo provides environmental weather observations.
- **Evidence Layer:** JSON and PDF files preserve generated shift documentation.
- **Integrity Layer:** SHA-256 hashing and reference hash storage support evidence integrity checks.
- **Verification Layer:** QR codes connect evidence records to a browser-based verification experience.

---

## 6. Technology Stack

| Layer | Technology |
|---|---|
| Frontend | HTML5, CSS3, JavaScript |
| Backend | Python, FastAPI |
| Weather Data | Open-Meteo API |
| Temperature Estimation | Stull Approximation |
| Data Integrity | SHA-256 |
| PDF Generation | ReportLab |
| QR Generation | Python QRCode |
| API Server | Uvicorn |
| Deployment | Render |
| Version Control | Git, GitHub |

---

## 7. Project Structure

```text
HeatLedger/
│
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── qr_code.py
│   │   └── ...
│   │
│   └── requirements.txt
│
├── frontend/
│   ├── index.html
│   ├── verify.html
│   ├── style.css
│   └── app.js
│
├── evidence/
│   ├── qr_codes/
│   ├── *.json
│   ├── *.pdf
│   └── *.sha256
│
└── README.md
```

---

## 8. Getting Started

### Prerequisites

- Python 3.10 or later
- pip
- Git

### Step 1: Clone the repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd HeatLedger
```

### Step 2: Install dependencies

```bash
cd backend
pip install -r requirements.txt
```

### Step 3: Start the backend

```bash
uvicorn app.main:app --reload
```

The application should now be available at:

- **Dashboard:** http://127.0.0.1:8000/
- **Health Check:** http://127.0.0.1:8000/health
- **API Documentation:** http://127.0.0.1:8000/docs

The FastAPI application also serves the frontend, so you do not need to start a separate frontend development server.

---

## 9. API Endpoints

| Endpoint | Method | Purpose |
|---|---|---|
| `/health` | GET | Checks backend availability |
| `/generate-demo` | POST | Generates a demo evidence record |
| `/verify/{record_id}` | GET | Checks evidence integrity |
| `/evidence/{filename}` | GET | Serves supported evidence files |

### Example: Verify an Evidence Record

```http
GET /verify/HL-7CC97A259945
```

A successful verification returns a response containing fields such as:

```json
{
  "verified": true,
  "status": "VALID",
  "record_id": "HL-7CC97A259945",
  "message": "Evidence integrity verified."
}
```

---

## 10. Live Demo

**[Launch HeatLedger](https://heatledger-n2l3.onrender.com/)**

Explore the dashboard, generate a demo evidence record, download its supporting documents, and scan its QR code to open the verification page.

### Demo Workflow

1. Open the live application.
2. Generate a demo exposure record.
3. Review the hourly exposure summary.
4. Download the generated evidence PDF or JSON.
5. Scan the generated QR code.
6. View the record's integrity verification result.

---

## 11. Limitations & Future Scope

HeatLedger is an early-stage prototype. Its current capabilities are intended to demonstrate an exposure documentation and evidence integrity workflow.

### Current Limitations

- Wet-bulb temperature is estimated using the Stull approximation.
- Risk classifications are prototype screening assumptions.
- Weather API observations do not necessarily represent the exact conditions at a worker's location.
- The prototype does not directly measure WBGT.
- Local filesystem storage on the current deployment is not guaranteed to persist across service restarts or redeployments.
- SHA-256 verification detects changes to the evidence JSON against its stored reference hash; it does not independently prove that the recorded event occurred.
- The reference hash is stored alongside the evidence file, so the current implementation does not provide independent protection against coordinated modification of both files.
- Worker-reported events are self-reported and are not independently verified.

### Future Scope

- Integration with on-site environmental sensors.
- WBGT sensor integration for more accurate workplace assessment.
- Persistent cloud-based evidence storage.
- Worker-specific exposure histories.
- Automated alerts for elevated exposure conditions.
- Expanded analytics and historical exposure trends.

---

## 12. Disclaimer

HeatLedger is a prototype intended for environmental exposure documentation and evidence integrity demonstration. Estimated wet-bulb temperatures and prototype risk categories are not substitutes for WBGT measurements, professional occupational health assessments, or applicable workplace safety standards.

---

## Built With Purpose

**HeatLedger — Make exposure visible. Keep evidence.**

