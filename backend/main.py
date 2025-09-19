
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import os
from .database import init_db
from .routers import auth, payments, invoices, support, admin

app = FastAPI(title="Areen Full App API")

# CORS origins (env ALLOWED_ORIGINS="https://app.example.com,https://www.example.com")
_env_origins = os.getenv("ALLOWED_ORIGINS")
if _env_origins:
    origins = [o.strip() for o in _env_origins.split(",") if o.strip()]
else:
    # default for local dev
    origins = ["http://localhost:3000", "http://127.0.0.1:3000"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def startup():
    init_db()

app.include_router(auth.router)
app.include_router(payments.router)
app.include_router(invoices.router)
app.include_router(support.router)
app.include_router(admin.router)

@app.get("/api/health")
def health():
    return {"status": "ok"}
