#!/bin/bash
# Setup script for PayProof (Unix/Linux/macOS)
set -e

echo "=== PayProof Backend Setup ==="
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp ../.env.example .env
echo "Backend setup complete."

echo ""
echo "=== Web Dashboard Setup ==="
cd ../web
npm install
echo "Web setup complete."

echo ""
echo "=== Mobile App Setup ==="
cd ../app
flutter pub get
echo "Mobile setup complete."

echo ""
echo "=== Quick Start ==="
echo "1. Start backend: cd backend && source .venv/bin/activate && python -m uvicorn app.main:app --host 127.0.0.1 --port 8000"
echo "2. Start web: cd web && npm run dev"
echo "3. Start mobile: cd app && flutter run"
echo ""
echo "PayProof is not a payment app and is not affiliated with NPCI or any bank."