from fastapi import FastAPI
import os
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

from app.database.database import Base, engine
from app.routes import auth, prediction, analytics, history, chatbot, explorer, ocr

# Ensure all database tables and indexes exist
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="NutriChem — Clinical Drug-Food Interaction Hub API",
    description="Production-grade clinical backend for the NutriChem Interaction Intelligence Platform.",
    version="2.0.0",
)

# Secure CORS configuration
ALLOWED_ORIGINS = os.getenv(
    "ALLOWED_ORIGINS",
    "http://127.0.0.1:8000,http://localhost:8000,http://127.0.0.1:3000,http://localhost:3000"
).split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in ALLOWED_ORIGINS if origin.strip()],
    allow_origin_regex=r"^https?://(localhost|127\.0\.0\.1)(:\d+)?$",
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

# Register route modules
app.include_router(auth.router)
app.include_router(prediction.router)
app.include_router(analytics.router)
app.include_router(history.router)
app.include_router(chatbot.router)
app.include_router(explorer.router)
app.include_router(ocr.router)


@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "service": "NutriChem Clinical DFI Platform",
        "version": "2.0.0"
    }

# Serve the complete frontend from the same origin; all API endpoints remain mounted above.
FRONTEND_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend")
app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")
