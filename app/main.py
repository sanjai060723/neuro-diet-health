"""FastAPI entry point for Neuro Diet - Health."""

from __future__ import annotations

import os
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.gemini_service import FREE_TIER_MODEL_CHAIN, generate_health_analysis
from app.schemas import AnalysisResponse, HealthInput

BASE_DIR = Path(__file__).resolve().parent.parent
STATIC_DIR = BASE_DIR / "static"


def _load_dotenv(env_path: Path) -> None:
    """Load simple KEY=VALUE lines from .env without requiring external packages."""
    if not env_path.exists():
        return
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        key = key.strip()
        val = val.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = val


_load_dotenv(BASE_DIR / ".env")

app = FastAPI(
    title="Neuro Diet - Health API",
    description="Zero-cost multilingual (English, Tamil, Hindi, Malayalam, Telugu, Kannada) AI diet & doctor-triage platform.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.get("/", include_in_schema=False)
def serve_home() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/manifest.json", include_in_schema=False)
def serve_manifest() -> FileResponse:
    return FileResponse(STATIC_DIR / "manifest.json", media_type="application/manifest+json")


@app.get("/sw.js", include_in_schema=False)
def serve_sw() -> FileResponse:
    return FileResponse(STATIC_DIR / "sw.js", media_type="application/javascript")


@app.get("/api/health")
def health_check() -> dict:
    has_server_key = bool((os.getenv("GEMINI_API_KEY") or "").strip())
    return {
        "status": "ok",
        "server_gemini_key_configured": has_server_key,
        "default_model": os.getenv("GEMINI_MODEL", FREE_TIER_MODEL_CHAIN[0]),
        "free_tier_models": FREE_TIER_MODEL_CHAIN,
        "supported_languages": ["en", "ta", "hi", "ml", "te", "kn"],
    }


@app.get("/api/demo-profiles")
def get_demo_profiles() -> list[dict]:
    """Three realistic invigilator demo presets covering Green, Amber, and Red doctor triage."""
    return [
        {
            "id": "healthy_green",
            "label": "Fit Student (Green - Doctor Not Needed)",
            "payload": {
                "profile_alias": "Arun (Demo Fit)",
                "age": 22,
                "gender": "male",
                "weight_kg": 66.0,
                "height_cm": 173.0,
                "hobby": "Badminton and sketching",
                "water_liters": 2.8,
                "steps_per_day": 8400,
                "screen_usage": {
                    "phone_hours": 2.0,
                    "laptop_hours": 3.5,
                    "tv_hours": 0.5,
                    "tablet_hours": 0.5,
                },
                "sleep_hours": 7.5,
                "diet_preference": "veg",
                "goal": "fitness_balance",
                "medical_conditions": [],
                "weekly_food_habits": (
                    "Mon-Fri: Idli sambar or poha breakfast, rice dal veg lunch, evening sundal/tea, "
                    "night 2 chapati. Weekend: masala dosa, paneer curry, 1 ice cream."
                ),
                "input_language": "en",
                "output_language": "en",
            },
        },
        {
            "id": "borderline_amber",
            "label": "Desk Coder (Amber - Optional Doctor Help)",
            "payload": {
                "profile_alias": "Priya (Demo Screen Strain)",
                "age": 27,
                "gender": "female",
                "weight_kg": 69.0,
                "height_cm": 159.0,
                "hobby": "Music listening and indoor gardening",
                "water_liters": 1.4,
                "steps_per_day": 3100,
                "screen_usage": {
                    "phone_hours": 4.2,
                    "laptop_hours": 6.5,
                    "tv_hours": 1.2,
                    "tablet_hours": 0.5,
                },
                "sleep_hours": 5.8,
                "diet_preference": "eggetarian",
                "goal": "fat_loss",
                "medical_conditions": [],
                "weekly_food_habits": (
                    "Skipped breakfast twice, coffee 3 cups daily, canteen fried rice/parotta 3 days, "
                    "biscuits at 5pm while coding, late dinner 10:30 PM noodles or rice."
                ),
                "input_language": "en",
                "output_language": "en",
            },
        },
        {
            "id": "high_risk_red",
            "label": "High Risk (Red - Doctor Consultation Required)",
            "payload": {
                "profile_alias": "Karthik (Demo Medical Triage)",
                "age": 41,
                "gender": "male",
                "weight_kg": 102.0,
                "height_cm": 170.0,
                "hobby": "Watching cricket and mobile gaming",
                "water_liters": 1.1,
                "steps_per_day": 1200,
                "screen_usage": {
                    "phone_hours": 5.5,
                    "laptop_hours": 4.5,
                    "tv_hours": 3.0,
                    "tablet_hours": 1.0,
                },
                "sleep_hours": 4.2,
                "diet_preference": "non_veg",
                "goal": "fat_loss",
                "medical_conditions": ["Type 2 Diabetes", "High Blood Pressure"],
                "weekly_food_habits": (
                    "Sweet milk tea 4 times/day, parotta and chicken gravy 3 nights, biryani twice, "
                    "deep-fried bajji/samosa snacks daily, sugary soda on weekend."
                ),
                "input_language": "en",
                "output_language": "en",
            },
        },
    ]


@app.post("/api/analyze", response_model=AnalysisResponse)
def analyze_health(payload: HealthInput) -> AnalysisResponse:
    return generate_health_analysis(payload)
