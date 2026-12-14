"""API & route integration tests for Neuro Diet - Health (socket-free for any environment)."""

from app.main import (
    analyze_health,
    app,
    get_demo_profiles,
    health_check,
    serve_home,
    serve_manifest,
    serve_sw,
)
from app.schemas import HealthInput


def test_static_and_health_endpoints():
    home_res = serve_home()
    assert home_res.path.name == "index.html"
    home_text = home_res.path.read_text(encoding="utf-8")
    assert "Neuro Diet - Health" in home_text
    assert 'id="homeTabView"' in home_text
    assert 'id="plannerTabView"' in home_text
    assert 'id="printAllWeeksSection"' in home_text
    assert 'id="apiModal"' not in home_text
    assert 'id="trackerPanel"' not in home_text
    assert 'id="themeToggleBtn"' not in home_text

    manifest_res = serve_manifest()
    assert manifest_res.path.name == "manifest.json"

    sw_res = serve_sw()
    assert sw_res.path.name == "sw.js"

    health = health_check()
    assert health["status"] == "ok"
    assert set(health["supported_languages"]) == {"en", "ta", "hi", "ml", "te", "kn"}
    assert health["free_tier_models"][0] == "gemini-3.5-flash-lite"

    openapi = app.openapi()
    assert "/api/analyze" in openapi["paths"]
    assert "/api/demo-profiles" in openapi["paths"]


def test_frontend_dom_ids_match_js():
    import re
    from pathlib import Path

    html = Path("static/index.html").read_text(encoding="utf-8")
    js = Path("static/js/app.js").read_text(encoding="utf-8")
    html_ids = set(re.findall(r'id="([a-zA-Z0-9_]+)"', html))
    js_refs = set(re.findall(r'\$\("([a-zA-Z0-9_]+)"\)', js))
    assert js_refs.issubset(html_ids), f"Missing IDs in index.html: {js_refs - html_ids}"


def test_blank_inputs_are_rejected():
    import pytest
    from pydantic import ValidationError

    with pytest.raises(ValidationError):
        HealthInput(
            age=25,
            gender="male",
            weight_kg=70.0,
            height_cm=170.0,
            hobby="   ",
            water_liters=2.0,
            steps_per_day=5000,
            weekly_food_habits="     ",
        )


def test_demo_profiles_endpoint():
    profiles = get_demo_profiles()
    assert len(profiles) == 3
    assert {p["id"] for p in profiles} == {"healthy_green", "borderline_amber", "high_risk_red"}

    for preset in profiles:
        assert preset["payload"]["input_language"] == "en"
        assert preset["payload"]["output_language"] == "en"
        validated = HealthInput.model_validate(preset["payload"])
        res = analyze_health(validated)
        assert res.output_language == "en"
        assert len(res.plan.weeks) == 4
        assert len(res.plan.weeks[0].days) == 7
        assert res.plan.doctor_notes.category in {
            "NOT_NEEDED",
            "OPTIONAL_GUIDANCE",
            "CONSULT_REQUIRED",
        }


def test_analyze_multilingual_fallback_all_three_languages(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)

    base_payload = {
        "profile_alias": "TestUser",
        "age": 25,
        "gender": "male",
        "weight_kg": 72.0,
        "height_cm": 172.0,
        "hobby": "Badminton",
        "water_liters": 2.0,
        "steps_per_day": 5500,
        "screen_usage": {
            "phone_hours": 3.0,
            "laptop_hours": 4.0,
            "tv_hours": 1.0,
            "tablet_hours": 0.5,
        },
        "sleep_hours": 7.0,
        "diet_preference": "veg",
        "goal": "fitness_balance",
        "medical_conditions": [],
        "weekly_food_habits": "Morning idli sambar, lunch rice dal, night chapati.",
        "input_language": "en",
    }

    for lang, expected_marker in [
        ("en", "Week 1"),
        ("ta", "வாரம் 1"),
        ("hi", "सप्ताह 1"),
        ("ml", "ആഴ്ച 1"),
        ("te", "వారం 1"),
        ("kn", "ವಾರ 1"),
    ]:
        payload = HealthInput.model_validate({**base_payload, "output_language": lang})
        data = analyze_health(payload)
        assert data.generation_source == "offline_smart_fallback"
        assert data.output_language == lang
        assert len(data.plan.weeks) == 4
        assert expected_marker in data.plan.weeks[0].theme_title
        assert len(data.plan.weeks[0].days) == 7
        assert len(data.plan.weeks[0].days[0].meals) == 5
        breakfasts = {d.meals[1].meal_items for d in data.plan.weeks[0].days}
        assert len(breakfasts) >= 5
        assert len(data.plan.grocery_list) >= 3
