
# Deployment Guide

## Enterprise AI Knowledge & Decision Intelligence System

## 1. Prerequisites

- Docker Engine or Docker Desktop
- Docker Compose
- Git
- MongoDB Atlas account
- Google Gemini API key
- Sufficient RAM and disk space
- Internet connectivity

## 2. Environment Setup

Create a .env file using .env.example.

Configure:

- MONGODB_URL
- GEMINI_API_KEY
- GEMINI_MODEL
- JWT_SECRET_KEY
- ACCESS_TOKEN_EXPIRE_MINUTES

Never commit actual credentials.

Generate a secure JWT signing secret:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

## 3. Build Docker Images

```bash
docker compose build
```

## 4. Start Application

```bash
docker compose up -d
```

## 5. Verify Container Status

```bash
docker compose ps
```

## 6. Application URLs

- Frontend: http://127.0.0.1:5173
- Backend: http://127.0.0.1:8000
- Swagger: http://127.0.0.1:8000/docs
- Health: http://127.0.0.1:8000/health

## 7. Application Logs

```bash
docker compose logs -f backend
```

```bash
docker compose logs -f frontend
```

## 8. Persistent Storage

The application uses Docker named volumes:

- qdrant_data
- model_cache

MongoDB Atlas provides external database storage.

Back up vector data and MongoDB data regularly.

Do not run multiple backend workers against the
same local Qdrant storage.

## 9. Stop Application

```bash
docker compose down
```

Do not use docker compose down -v unless
persistent volume deletion is intentional.

## 10. Update Application

```bash
docker compose up -d --build
```

## 11. Monitor Resources

```bash
docker stats --no-stream
```

## 12. Cloud Deployment Checklist

- Optimize backend Docker image size.
- Measure peak memory and CPU consumption.
- Provision a suitable Linux server.
- Configure Docker and Docker Compose.
- Configure secure environment variables.
- Rotate development credentials.
- Configure MongoDB network access.
- Configure persistent storage and backups.
- Configure Nginx reverse proxy.
- Replace localhost frontend API configuration.
- Configure HTTPS and domain name.
- Restrict public backend access.
- Review registration and authorization policies.
- Configure rate limiting and monitoring.
- Perform security and load testing.

## 13. Deployment Status

Local Docker deployment: Completed.

Public cloud deployment: Pending.

Production security and scalability testing: Pending.
