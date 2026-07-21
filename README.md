# 🛡️ AI Fraud Investigation Agent

An autonomous, multi-registry fraud audit and compliance agent built with **Pydantic AI**, **Gemini 2.0**, **FastAPI**, **Firebase Firestore** (with a local JSON fallback datastore), and featuring an interactive **Streamlit Dashboard** and a **Next.js Web Frontend**.

---

## 📸 Dashboard Preview

Here is a preview of the interactive Streamlit Dashboard displaying risk dimension scores (via a Plotly radar chart), metrics cards, recommended action status, and a list of detected red flags:

![AI Fraud Investigation Dashboard](assets/dashboard_preview.png)

---

## 🚀 Key Features

* **Multi-Registry Crawler Agent (Pydantic AI)**: An intelligent sub-agent that automatically executes 6 core auditing tools:
  * **Business Registration Check**: Verifies active status, filing dates, jurisdiction, and registered agent details.
  * **Professional License Verification**: Validates license status, holder matching, expiration, and logs disciplinary actions.
  * **Property Records Lookup**: Cross-references USPS deliverability, property type (residential vs commercial), and virtual office registration densities.
  * **Street View & Vision Analysis**: Analyzes physical presence signals and signage to confirm operational legitimacy.
  * **Court Records & OFAC Lookup**: Scans for bankruptcies, federal SEC/FTC enforcement actions, SAM exclusions, and OFAC SDN sanctions list.
  * **Adverse Media Scan**: Gathers digital footprint signals, BBB ratings, CFPB complaints, and domain age analytics.
* **Hybrid Storage Layer**: Syncs investigations directly to **Firebase Firestore** with an automatic fallback to local JSON database storage (`backend/db_fallback.json`) if remote credentials are not provided.
* **Streamlit & React Frontends**:
  * **Streamlit Dashboard (Pure Python)**: Modern, responsive, Outfit & Inter themed client with Plotly radar charts, expanders for raw tool traces, and JSON report downloads.
  * **Next.js Application**: Enterprise-grade React web interface with proxy routing to delegating API endpoints.
* **Interactive CLI Runner**: A unified, interactive PowerShell script to quickly configure, verify, and run any part of the project with a single command.

---

## 📂 Repository Structure

The project directory is structured cleanly into dedicated modules:

```text
├── assets/                  # Project images and preview screenshots
├── backend/
│   ├── app/                 # Python backend package
│   │   ├── __init__.py
│   │   ├── agent.py         # Pydantic AI agent and decision logic
│   │   ├── db.py            # Firestore and JSON fallback datastore
│   │   ├── main.py          # FastAPI service endpoints
│   │   ├── schemas.py       # Pydantic schemas (V2)
│   │   └── tools.py         # Mock registry crawlers and vision analysis
│   ├── tests/               # Backend unit test suite
│   │   └── test_backend.py
│   ├── requirements.txt     # Python dependencies
│   └── db_fallback.json     # Local database fallback
├── frontend/                # Next.js web application
│   ├── src/
│   ├── package.json
│   ├── tsconfig.json
│   └── next.config.ts
├── run_dev.ps1              # Unified launcher script
├── streamlit_app.py         # Streamlit dashboard entrypoint
└── README.md
```

---

## 🛠️ Installation & Setup

### 1. Configure Environment Variables
Create a `.env` file in the root of the project:
```env
# Gemini API Key (Required for real agent execution, otherwise runs in dry-run fallback mode)
GEMINI_API_KEY=your-gemini-api-key

# Optional: Path to Firebase Service Account JSON
# If omitted, local JSON fallback is used automatically
FIREBASE_SERVICE_ACCOUNT_KEY=path/to/firebase-credentials.json
```

### 2. Set Up Python Environment
Create a virtual environment and install dependencies:
```bash
python -m venv backend/venv
# On Windows:
.\backend\venv\Scripts\activate
# On macOS/Linux:
source backend/venv/bin/activate

pip install -r backend/requirements.txt
```

---

## 🏃 Running the Application

Use the interactive PowerShell runner script from the project root:
```powershell
.\run_dev.ps1
```

You can select:
1. **Option 1 (Streamlit)**: Launches the dashboard immediately at `http://localhost:8501`. (Pure Python - fast and recommended).
2. **Option 2 (Next.js + FastAPI)**: Installs frontend dependencies (if missing), spins up the FastAPI backend on port `8000`, and starts the Next.js dev server on `http://localhost:3000`.

---

## 🧪 Testing

To run the backend unit tests and verify the schema validation, tool scoring logic, and local database fallbacks:
```bash
python -m unittest backend.tests.test_backend
```
