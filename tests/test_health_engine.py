"""Unit tests for deterministic health calculations and doctor triage safety."""

from app.health_engine import compute_metrics, evaluate_doctor_triage
from app.schemas import HealthInput, ScreenUsage


def test_healthy_profile_triggers_not_needed():
    payload = HealthInput(
        age=23,
        gender="male",
        weight_kg=66.0,
        height_cm=173.0,
        hobby="Badminton",
        water_liters=2.8,
        steps_per_day=8500,
        screen_usage=ScreenUsage(phone_hours=2.0, laptop_hours=3.0, tv_hours=0.5, tablet_hours=0.0),
        sleep_hours=7.5,
        weekly_food_habits="Idli sambar, dal rice, chapati and vegetables.",
        output_language="en",
    )
    metrics = compute_metrics(payload)
    triage = evaluate_doctor_triage(payload, metrics)

    assert 21.0 <= metrics.bmi <= 23.0
    assert triage.category == "NOT_NEEDED"
    assert triage.badge_color == "green"
    assert triage.ai_diet_safety_mode == "FULL_PLAN"


def test_screen_strain_and_low_steps_triggers_optional_guidance():
    payload = HealthInput(
        age=28,
        gender="female",
        weight_kg=68.0,
        height_cm=160.0,
        hobby="Music",
        water_liters=1.4,
        steps_per_day=3000,
        screen_usage=ScreenUsage(phone_hours=4.0, laptop_hours=5.0, tv_hours=1.0, tablet_hours=0.5),
        sleep_hours=5.5,
        weekly_food_habits="Coffee, fried rice, biscuits, late dinner.",
        output_language="ta",
    )
    metrics = compute_metrics(payload)
    triage = evaluate_doctor_triage(payload, metrics)

    assert metrics.total_screen_hours == 10.5
    assert triage.category == "OPTIONAL_GUIDANCE"
    assert triage.badge_color == "amber"
    assert triage.ai_diet_safety_mode == "MODERATE_GUIDED"
    assert "மருத்துவர்" in triage.category_title


def test_medical_condition_and_obesity_triggers_consult_required():
    payload = HealthInput(
        age=42,
        gender="male",
        weight_kg=104.0,
        height_cm=170.0,
        hobby="Watching TV",
        water_liters=1.0,
        steps_per_day=1200,
        screen_usage=ScreenUsage(phone_hours=5.0, laptop_hours=4.0, tv_hours=3.0, tablet_hours=1.0),
        sleep_hours=4.0,
        medical_conditions=["Type 2 Diabetes"],
        weekly_food_habits="Tea 4 times, biryani, samosa, parotta.",
        output_language="hi",
    )
    metrics = compute_metrics(payload)
    triage = evaluate_doctor_triage(payload, metrics)

    assert metrics.bmi >= 30.0
    assert triage.category == "CONSULT_REQUIRED"
    assert triage.badge_color == "red"
    assert triage.ai_diet_safety_mode == "SAFE_BASELINE_ONLY"
    assert "डॉक्टर" in triage.category_title
