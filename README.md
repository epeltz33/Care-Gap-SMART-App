# Care Gap SMART App
 
A SMART on FHIR application that finds gaps in preventive and chronic-disease care, such as a diabetic patient with no HbA1c in the past year or an overdue screening, and shows the clinical evidence behind each one.
 
> **Synthetic data only.** This project uses Synthea-generated patients and public FHIR sandboxes. It has never touched real patient data.
 
**Status:** 🚧 In development (Phase 1 of 4)
 
## Why this exists
 
Care gaps are one of the most practical problems in healthcare IT: the data needed to spot them already sits in the EHR, but it's spread across conditions, lab results, and medication orders coded in different terminologies. This app connects to an EHR the same way production clinical apps do, through the SMART App Launch framework and the FHIR R4 API, and turns that scattered data into a short, explainable list of gaps.
 
I built it to combine my background in health sciences (B.S., Stockton University) with full-stack engineering. The clinical logic and the engineering are both deliberate parts of the design.
 
## What it does (planned)
 
- **SMART launch**: standalone launch and EHR launch (tested with the SMART Health IT launcher)
- **Patient summary**: demographics, active conditions, recent labs, and active medications, read from FHIR
- **Care-gap detection**: configurable rules (e.g., diabetes HbA1c monitoring, age-based screenings), each gap shown with the evidence that triggered it
- **Role-based access**: clinician vs. front-desk views
- **Audit trail**: every patient-data access is logged
## Architecture
 
```
React SPA  ──►  Flask (backend-for-frontend)  ──►  SMART authorization server
                      │                       ──►  FHIR R4 server
                      ▼
                  PostgreSQL
           (sessions, roles, audit log only)
```
 
Key design decisions:
 
- **Tokens stay server-side.** Flask acts as a confidential OAuth client and holds access tokens in the server session. The browser only ever has an httpOnly session cookie, which removes token theft via XSS.
- **No clinical data is stored.** The EHR remains the source of truth. Postgres holds only sessions, roles, and an append-only audit log.
- **Minimum-necessary scopes.** The app requests only the SMART scopes each feature needs (e.g., `patient/Observation.rs`).
- **Rules as data.** Care-gap rules are YAML definitions using standard codes (LOINC, SNOMED CT, ICD-10, RxNorm), evaluated by a generic engine, so adding a rule doesn't require new code.
- **Endpoint discovery.** Auth endpoints come from `.well-known/smart-configuration`, so the same app runs against the SMART sandbox, a local HAPI server, or an EHR vendor sandbox.
More detail lives in [`docs/decisions.md`](docs/decisions.md).
 
## Tech stack
 
Python · Flask · SQLAlchemy/Alembic · PostgreSQL · React (Vite) · FHIR R4 · SMART App Launch (OAuth2 + PKCE) · HAPI FHIR · Synthea · pytest · Docker · GitHub Actions
 
## Getting started
 
Prerequisites: Python 3.12, Node 20+, Docker.
 
```bash
git clone https://github.com/epeltz33/care-gap-smart-app.git
cd care-gap-smart-app
cp .env.example .env            # fill in your SMART client ID and Flask secret
 
docker compose up -d            # Postgres + local HAPI FHIR server
python scripts/load_synthea.py ./synthea-output
 
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
alembic upgrade head
flask --app app run --debug
 
cd ../frontend
npm install && npm run dev
```
 
## Testing
 
- **Unit tests** evaluate care-gap rules against small Synthea fixture bundles.
- **Integration tests** run against a real HAPI FHIR server in Docker, seeded with synthetic patients. This runs in CI on every pull request.
```bash
cd backend && pytest tests/unit
cd backend && pytest tests/integration   # requires docker compose up
```
 
## Roadmap
 
- [ ] **Phase 1**: Standalone SMART launch; patient summary (demographics, conditions, labs)
- [ ] **Phase 2**: Rules engine and care-gap dashboard with evidence
- [ ] **Phase 3**: Role-based access, audit log, HAPI-backed integration tests in CI, deployment
- [ ] **Phase 4**: EHR launch; run against Epic's FHIR sandbox (open.epic)
## License
 
MIT
