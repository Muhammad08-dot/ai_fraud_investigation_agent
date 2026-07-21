# Python (FastAPI + Pydantic AI) & Firebase Backend Migration Plan

## Goal
Migrate the mock TypeScript investigation runner to a Python backend using **Pydantic AI** and **Firebase Firestore** (with local JSON fallback), proxying Next.js requests to the Python service.

## Tasks
- [x] Task 1: Create Python `backend/requirements.txt` with `fastapi`, `uvicorn`, `pydantic-ai`, `google-genai`, `firebase-admin`, `python-dotenv`. → Verify: File created.
- [x] Task 2: Define Pydantic models in `backend/schemas.py` mirroring `src/lib/types.ts` structures (SubjectInput, ToolCall, RedFlag, FraudPattern, Evidence, InvestigationReport). → Verify: Schema file compiled.
- [x] Task 3: Create `backend/db.py` to handle Firebase Firestore credentials and fallback to local `backend/db_fallback.json`. → Verify: Test db read/write script runs successfully.
- [x] Task 4: Create Pydantic AI Agent in `backend/agent.py` with 6 tool functions matching the original Ts tools. → Verify: Agent script executes successfully.
- [x] Task 5: Create FastAPI endpoints in `backend/main.py` (`POST /api/investigate`, `GET /api/investigations`, `GET /api/investigations/{id}`). → Verify: Run server and test endpoints with curl/Postman.
- [x] Task 6: Refactor Next.js API routes (`src/app/api/investigate/route.ts` etc.) to proxy all requests to the FastAPI backend at `http://127.0.0.1:8000`. → Verify: Start both servers, run an investigation via the frontend, and view the report.

## Done When
- [x] The Python backend runs the Pydantic AI agent, executes the tools, and saves results to Firebase (or fallback JSON).
- [x] The Next.js frontend fetches all investigation lists and detailed reports from the Python service via proxy routes.
