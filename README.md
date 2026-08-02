# Self-Service Printing & Scanning Kiosk

Self-service printing and scanning kiosk designed for Raspberry Pi 5 running Python FastAPI backend and Vue 3 + TypeScript frontend.

## Architecture

- **Backend**: Python 3.12+ / FastAPI / SQLAlchemy / SQLite
- **Frontend**: Vue 3 / TypeScript / Vite / Pinia / Vue Router
- **Database**: SQLite (`database/kiosk.db`)
- **Hardware Layer**: Mock interfaces ready for CUPS, SANE, and Coin Acceptor integration

## Directory Structure

```text
printing-kiosk/
├── backend/          # Python FastAPI server & Hardware abstraction
├── frontend/         # Vue 3 Touchscreen Kiosk & Admin UI
├── database/         # SQLite database storage & migrations
├── docs/             # Documentation
├── scripts/          # System deployment & startup scripts
├── assets/           # Media & static assets
└── README.md
```

## Quick Start

### Backend Setup
```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8001
```

### Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

Customer Kiosk UI will be available at `http://localhost:5173`.
Backend API docs will be available at `http://localhost:8001/docs`.
# ps-kiosk
