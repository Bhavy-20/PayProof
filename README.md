# PayProof

PayProof protects BOTH sides of a UPI payment — sender and receiver — and works alongside ANY UPI app.

## Overview

**Positioning:** "Works with every UPI app. Verify before you trust."

PayProof is not a payment app and is not affiliated with NPCI or any bank. In real-world mode it only verifies and warns — it never initiates or moves real money. It also contains a clearly labelled **SANDBOX** payment simulator (virtual money only) that behaves like a real payment app so the whole product can be demonstrated end to end.

## Architecture

| Layer | Technology |
|-------|-----------|
| Mobile | Flutter (Dart), Android first |
| Backend | Python FastAPI (async) + WebSocket |
| Database | SQLite (dev), PostgreSQL via DATABASE_URL |
| Web Dashboard | React + Vite + TypeScript |
| ML | scikit-learn, XGBoost, Pandas, NumPy, networkx |

## Repository Structure

```
app/          Flutter Android app
web/          React + Vite + TypeScript dashboard
backend/      FastAPI backend service
cloudflare/   Cloudflare Worker gateway configuration
scripts/      Synthetic data, training, evaluation, red-team tools
data/         SMS templates, playbooks, brand lists, PSP handles
reports/      Evaluation and drift reports
docs/         SECURITY.md, THREAT_MODEL.md, PRIVACY.md, CLOUDFLARE.md, DESIGN_SYSTEM.md
```

## Quick Start

### Backend

```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
source .venv/bin/activate
pip install -r requirements.txt
cp ../.env.example .env
python -m app.main
```

Then open `http://localhost:8000/docs` for the API docs and `http://localhost:8000/api/health` for health check.

### Web Dashboard

```bash
cd web
npm install
npm run dev
```

Then open `http://localhost:5173`.

### Mobile App

```bash
cd app
flutter pub get
flutter run
```

Requires Flutter SDK and an Android emulator or device.

## Documentation

- `docs/SECURITY.md` — OWASP MASVS mapping and security controls
- `docs/THREAT_MODEL.md` — Threat model (fraudulent payers, QR swappers, phishing, SIM swap, etc.)
- `docs/PRIVACY.md` — Privacy and DPDP Act compliance
- `docs/CLOUDFLARE.md` — Cloudflare production profile
- `docs/DESIGN_SYSTEM.md` — Design tokens and component guidance

## Known Limitations

- Not independently audited or penetration-tested; hardened prototype.
- ML detectors are not 100% accurate — always verify before trusting.
- Google Play's SMS/notification permission restrictions apply; sideload/APK path available.
- The real UPI PIN is entered through the bank's/NPCI's SDK — PayProof's keypad is for the sandbox only.