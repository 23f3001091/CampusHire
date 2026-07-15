# CampusHire
CampusHire is a full-stack placement portal application designed to streamline campus recruitment processes for institutes. The system enables admins, companies, and students to interact through a role-based platform for managing placement drives, applications, approvals, and reports.

## Project structure
- Backend: `PPbackend`
- Frontend: `PPfrontend`

## Prerequisites
- Python 3.10+
- Node.js 18+
- Redis running locally on port `6379`
- WSL (recommended for backend development)
- PowerShell (used here for frontend commands)

## Backend setup (WSL)
Open WSL and run:

```bash

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Start Redis if it is not already running:

```bash
redis-server
```

Start the Flask backend:

```bash
python app.py
```

The backend will run at:
- http://localhost:5000

## Frontend setup (PowerShell)
Open PowerShell and run:

```powershell
cd "C:\Users\Yuvraj Singh\Documents\IITM\MAD2_project_jan\placement_portal_application\CampusHire\PPfrontend"
npm install
npm run dev
```

The frontend will run at:
- http://localhost:5173

## Verify caching functionality
Once both services are running, you can test the Redis-based caching flow:

```bash

python verify_cache.py --token <JWT_TOKEN> --base-url http://localhost:5000/api/
```

Use a valid JWT token from a logged-in user to verify cache hits and invalidation.

## Default login credentials
- Admin:
  - Email: `admin@placement.edu`
  - Password: `admin123`

## Notes
- The backend uses Redis database `1` for API caching and leaves database `0` for Celery tasks.
- If Redis is not available, the app will still run, but caching will be skipped gracefully.
