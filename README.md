# Medical De-Identification System

This project is a full-stack application for de-identifying sensitive medical documents (PHI).

## Tech Stack
- **Backend**: FastAPI (Python)
- **Frontend**: React + TypeScript (Vite)
- **Database**: PostgreSQL
- **Storage**: MinIO (S3 compatible)
- **Queue/Cache**: Redis + Celery
- **Containerization**: Docker & Docker Compose

## Prerequisites
- Docker & Docker Compose
- Node.js 18+ (for local frontend dev)
- Python 3.11+ (for local backend dev)

## Quick Start (Recommended)

The easiest way to run the entire system is using Docker Compose.

1. **Build and Start All Services**:
   ```bash
   docker-compose up --build
   ```

2. **Access the Application**:
   - **Frontend**: http://localhost:3000
   - **Backend API Docs**: http://localhost:8000/docs
   - **MinIO Console**: http://localhost:9001 (User: `minioadmin`, Pass: `minioadmin`)

3. **Stop the Application**:
   ```bash
   docker-compose down
   ```

## Development Setup (Manual)

If you prefer running services locally without Docker (e.g., for debugging):

### 1. Start Infrastructure (DB, Redis, MinIO)
You still need the database and other services running.
```bash
docker-compose up -d db redis minio
```

### 2. Backend Setup
Navigate to the `backend` directory:
```bash
cd backend
```

Create a virtual environment and install dependencies:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

Run database migrations:
```bash
# Ensure Alembic is configured (or let the app create tables if using base class metadata)
# For now, the app initializes DB on startup if configured.
```

Start the API server:
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Start the Celery worker (in a separate terminal):
```bash
celery -A app.worker.celery_app worker --loglevel=info
```

### 3. Frontend Setup
Navigate to the `frontend` directory:
```bash
cd frontend
```

Install dependencies:
```bash
npm install
```

Start the development server:
```bash
npm run dev
```
Access at http://localhost:5173

## Default Login (after first run)
On first startup, the app seeds a default tenant and super admin user:
- **Email**: `admin@example.com`
- **Password**: `admin123`

Use these to sign in at http://localhost:3000/login (or http://localhost:5173 when running frontend dev locally).

## Troubleshooting
- **Docker permission**: If you see `Permission denied` for the Docker socket, run `sudo docker-compose up --build` or add your user to the `docker` group.
- **Frontend API Connection**: Ensure `VITE_API_URL` in `frontend/.env` (or Docker env) points to `http://localhost:8000/api`. The browser calls this URL, so use `localhost` (not `api` or container name) when using Docker.
- **Database Connection**: Ensure `DATABASE_URL` is set correctly in `backend/.env`. With Docker Compose, the API uses `db:5432`; for local backend use `localhost:5433` (host port).
- **CORS**: Backend allows `http://localhost:3000` and `http://localhost:5173` by default. Override with `BACKEND_CORS_ORIGINS` if needed.
- **MinIO**: The bucket `medical-documents` is created automatically on first use.
