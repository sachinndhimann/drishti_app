# Drishti - Observe. Reflect. Awaken.

Production-grade self-inquiry journaling platform with:
- FastAPI backend (Python 3.11+, SQLAlchemy 2.0, Alembic)
- PostgreSQL (production) + SQLite fallback (local or tests)
- Redis + Celery (scheduled reminders)
- OpenAI-powered theme detection with deterministic fallback classifier
- React Native (Expo + TypeScript) mobile frontend
- Docker, Nginx reverse proxy, CI workflow, structured logging, health probes

## Architecture Diagram

```mermaid
flowchart LR
  mobile[React Native Expo App] -->|HTTPS /api/v1| nginx[Nginx Reverse Proxy]
  nginx --> api[FastAPI App]
  api --> pg[(PostgreSQL)]
  api --> redis[(Redis Cache/Broker)]
  worker[Celery Worker] --> redis
  beat[Celery Beat Scheduler] --> redis
  worker --> pg
  api --> openai[OpenAI API]
  worker --> expo[Expo Push API]
```

## Repository Layout

```text
drishti/
├── backend/
│   ├── app/
│   ├── alembic/
│   ├── tests/
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── app/
│   ├── components/
│   ├── services/
│   └── app.json
├── infra/nginx/nginx.conf
├── postman/drishti.postman_collection.json
├── docker-compose.yml
├── Makefile
├── .env.example
├── .env.dev
├── .env.prod
└── README.md
```

## Core Features Implemented

1. Authentication
- JWT access + refresh tokens
- Bcrypt password hashing
- Register, login, refresh, profile endpoints

2. Check-In Engine
- Active question retrieval
- Structured journal submission
- User history retrieval

3. AI Theme Detection
- OpenAI structured extraction for:
  - `boredom`, `fear`, `insecurity`, `restlessness`, `gossip`, `silence_aversion`
- Keyword fallback classifier when OpenAI is unavailable

4. Recommendation Engine
- Theme-to-recommendation mapping (quote/action/teaching/silent_practice)
- Deduplication and mixed-type selection (3-5)
- Recommendation logs per check-in

5. Reminder System
- User frequency support: biweekly/monthly/quarterly
- Celery Beat schedule + worker dispatch
- Expo Push API integration
- Silent mode respected

6. Dashboard APIs
- Theme frequency trend aggregation
- Recent check-ins feed

## API Documentation

Base URL (local): `http://localhost:8080/api/v1`

### Auth
- `POST /auth/register`
- `POST /auth/login`
- `POST /auth/refresh`
- `GET /auth/me`

### Check-In + Recommendations
- `GET /questions`
- `POST /checkin`
- `GET /checkin/history`
- `GET /recommendations?checkin_id=<id>`

### Dashboard + Settings
- `GET /dashboard/themes-trend`
- `GET /dashboard/recent-checkins`
- `GET /settings/me`
- `PATCH /settings/me`

### Health
- `GET /health/live`
- `GET /health/ready`

## Example curl Requests

Register:
```bash
curl -X POST http://localhost:8080/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"demo@example.com","password":"supersecure","frequency":"monthly"}'
```

Login:
```bash
curl -X POST http://localhost:8080/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"demo@example.com","password":"supersecure"}'
```

Submit check-in:
```bash
curl -X POST http://localhost:8080/api/v1/checkin \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <ACCESS_TOKEN>" \
  -d '{"responses":[{"question_id":1,"answer":"I felt afraid and restless this week."}]}'
```

Theme trend:
```bash
curl http://localhost:8080/api/v1/dashboard/themes-trend \
  -H "Authorization: Bearer <ACCESS_TOKEN>"
```

## Postman Collection JSON

Full collection: [postman/drishti.postman_collection.json](postman/drishti.postman_collection.json)

Snippet:
```json
{
  "info": {
    "name": "Drishti API Collection"
  },
  "variable": [
    { "key": "base_url", "value": "http://localhost:8080/api/v1" }
  ]
}
```

## Local Setup

### Prerequisites
- Docker Desktop
- Make
- Node.js 20+ (for frontend local run)

### One-command backend stack
```bash
make dev
```

This starts:
- `postgres`
- `redis`
- `backend` (FastAPI + auto-migrations + seed)
- `celery_worker`
- `celery_beat`
- `nginx` (public entrypoint on `:8080`)

### Other Make commands
```bash
make migrate
make seed
make test
make down
```

### Run mobile app
```bash
cd frontend
npm install
npm start
```

Set API base URL if needed:
```bash
EXPO_PUBLIC_API_BASE_URL=http://<your-host>:8080/api/v1
```

## Environment Variables Guide

Copy `.env.example` and adapt values for each environment.

Important variables:
- `SECRET_KEY`: JWT signing secret
- `DATABASE_URL`: PostgreSQL or SQLite URL
- `REDIS_URL`: Celery broker/result backend
- `OPENAI_API_KEY`: enables OpenAI theme detection
- `USE_MOCK_AI`: forces fallback classifier for local/offline
- `CORS_ORIGINS`: comma-separated origins
- `RATE_LIMIT_PER_MINUTE`: global default rate limit

## Migration Commands

Local in Docker:
```bash
make migrate
```

Manual:
```bash
cd backend
alembic upgrade head
```

## Deployment Walkthrough

### Option A: AWS ECS (Fargate)
1. Build and push backend image to ECR.
2. Provision RDS PostgreSQL + ElastiCache Redis.
3. Create ECS services:
   - API service (Gunicorn command in `backend/Dockerfile`)
   - Celery worker service
   - Celery beat service
4. Put Nginx in front (ALB + ECS sidecar or dedicated service), or route ALB directly to API service.
5. Store secrets in AWS Secrets Manager / SSM Parameter Store.
6. Run `alembic upgrade head` as a one-off ECS task before rollout.

### Option B: GCP Cloud Run
1. Build/push backend image to Artifact Registry.
2. Deploy API service to Cloud Run.
3. Use Cloud SQL (PostgreSQL) + Memorystore (Redis).
4. Deploy worker and beat as separate Cloud Run jobs/services.
5. Inject env vars via Secret Manager.
6. Run migrations via Cloud Run job before traffic shift.

## Scaling Strategy

- Horizontal API scaling:
  - Increase Gunicorn workers per instance
  - Scale replicas behind load balancer
- Async task scaling:
  - Independent worker autoscaling based on Redis queue depth
- Database:
  - Use managed PostgreSQL with read replicas
  - Add indexes and query profiling for dashboard-heavy growth
- Caching:
  - Cache frequently accessed resources (`/questions`, dashboard aggregates) in Redis
- Resilience:
  - Health probes for orchestration restarts
  - Structured logs for centralized observability (ELK/Cloud Logging)

## Security Posture

- JWT auth with short-lived access token + refresh flow
- Password hashing via bcrypt
- Input validation via Pydantic v2
- CORS controlled by env config
- Rate limiting via SlowAPI middleware
- No hardcoded secrets (env-driven)
- Production-safe exception handler

## CI

GitHub Actions workflow at `.github/workflows/ci.yml`:
- Python 3.11
- Install backend dependencies
- Execute pytest suite

## Future Roadmap

1. Role-based feature gates and admin moderation tools
2. Multi-tenant workspace support
3. Evidence-based intervention packs and personalization feedback loops
4. Web dashboard for counselors/coaches
5. Advanced analytics pipeline (theme drift, retention, engagement cohorts)
6. Push token lifecycle management and delivery telemetry dashboard

