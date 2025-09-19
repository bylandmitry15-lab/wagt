
# Areen — Полный сайт + демо личного кабинета

## Состав
- **web (Nginx)** — сайт на `/`, проксирует `/app` → фронт, `/api` → backend
- **frontend (React/Vite)** — демо-кабинет
- **backend (FastAPI)** — auth, payments, invoices (PDF), tickets, admin
- **db (Postgres)**, **adminer**

## Запуск
```bash
cp .env.example .env
docker compose up -d --build
# Сайт:         http://localhost/
# Кабинет демо: http://localhost/app
# API docs:     http://localhost/api/docs
# Adminer:      http://localhost:8080
```
