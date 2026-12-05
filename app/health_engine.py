"""Deterministic health metrics, neuro-screen index, and doctor triage engine."""

from app.i18n import ACTIVITY_LABELS, BMI_LABELS, DOCTOR_TEMPLATES, REASON_TEXTS
from app.schemas import (
    DeterministicMetrics,
    DoctorCategory,
    DoctorConsultationReport,
    HealthInput,
)


def compute_metrics(data: HealthInput) -> DeterministicMetrics:
    """Compute BMI, BMR, TDEE, hydration target, neuro-screen strain, and wellness score."""
    lang = data.output_language
    height_m = data.height_cm / 100.0
    bmi = round(data.weight_kg / (height_m * height_m), 1)

    if bmi < 18.5:
        bmi_code = "underweight"
    elif bmi < 25.0:
        bmi_code = "normal"
    elif bmi < 30.0:
        bmi_code = "overweight"
    else:
        bmi_code = "obese"

    bmi_category = BMI_LABELS[lang][bmi_code]
    ideal_min = round(18.5 * (height_m * height_m), 1)
    ideal_max = round(24.9 * (height_m * height_m), 1)

    # Mifflin-St Jeor BMR
    gender_offset = 5 if data.gender == "male" else (-161 if data.gender == "female" else -78)
    bmr = round((10 * data.weight_kg) + (6.25 * data.height_cm) - (5 * data.age) + gender_offset)

    steps = data.steps_per_day
    if steps < 4000:
        multiplier = 1.25
        act_key = "sedentary"
    elif steps < 7500:
        multiplier = 1.4
        act_key = "light"
    elif steps < 11000:
        multiplier = 1.55
        act_key = "moderate"
    else:
        multiplier = 1.7
        act_key = "high"

    tdee = round(bmr * multiplier)

    # Goal calorie adjustment (safe bounds)
    if data.goal == "fat_loss":
        raw_target = tdee - 350
    elif data.goal == "muscle_tone":
        raw_target = tdee + 200
    else:
        raw_target = tdee

    min_safe = 1400 if data.gender == "male" else 1200
    target_calories = max(min_safe, round(raw_target / 25) * 25)

    # Recommended hydration: ~35 ml/kg + extra for steps
    rec_water = round(max(2.0, (data.weight_kg * 0.035) + (steps / 10000.0) * 0.4), 1)
    water_deficit = round(max(0.0, rec_water - data.water_liters), 1)

    total_screen = data.screen_usage.total_hours
    if total_screen <= 4.0:
        screen_risk = "low"
    elif total_screen <= 7.0:
        screen_risk = "moderate"
    elif total_screen <= 10.0:
        screen_risk = "high"
    else:
        screen_risk = "critical"

    # Neuro-strain score (0..100, higher = more digital & sedentary strain)
    screen_component = min(50, round((total_screen / 12.0) * 50))
    sedentary_component = min(25, round(max(0.0, (8000 - steps) / 8000.0) * 25))
    sleep_penalty = min(15, round(max(0.0, (7.0 - data.sleep_hours) / 3.0) * 15))
    hydration_penalty = min(10, round((water_deficit / 2.0) * 10))
    neuro_strain = min(100, screen_component + sedentary_component + sleep_penalty + hydration_penalty)

    # Overall wellness score (0..100, higher = healthier)
    bmi_penalty = 0 if bmi_code == "normal" else (12 if bmi_code in ("underweight", "overweight") else 24)
    condition_penalty = min(25, len(_meaningful_conditions(data.medical_conditions)) * 12)
    wellness_score = max(10, min(98, 100 - round(neuro_strain * 0.55) - bmi_penalty - condition_penalty))

    return DeterministicMetrics(
        bmi=bmi,
        bmi_category=bmi_category,
        bmi_category_code=bmi_code,
        bmr_kcal=bmr,
        tdee_kcal=tdee,
        target_calories_kcal=target_calories,
        recommended_water_liters=rec_water,
        water_deficit_liters=water_deficit,
        total_screen_hours=total_screen,
        screen_risk_level=screen_risk,
        neuro_strain_score=neuro_strain,
        wellness_score=wellness_score,
        ideal_weight_min_kg=ideal_min,
        ideal_weight_max_kg=ideal_max,
        activity_level_label=ACTIVITY_LABELS[lang][act_key],
    )


def _meaningful_conditions(conditions: list[str]) -> list[str]:
    ignored = {"none", "nil", "no", "healthy", "nothing", "na", "n/a"}
    return [c for c in conditions if c.strip().lower() not in ignored]


def evaluate_doctor_triage(
    data: HealthInput,
    metrics: DeterministicMetrics,
) -> DoctorConsultationReport:
    """
    Deterministic clinical safety triage attached to EVERY run.
    Returns one of: NOT_NEEDED, OPTIONAL_GUIDANCE, or CONSULT_REQUIRED.
    """
    lang = data.output_language
    reasons_dict = REASON_TEXTS[lang]
    templates = DOCTOR_TEMPLATES[lang]
    conditions = _meaningful_conditions(data.medical_conditions)

    high_risk_reasons: list[str] = []
    moderate_reasons: list[str] = []

    if conditions:
        high_risk_reasons.append(
            reasons_dict["medical_conditions"].format(conds=", ".join(conditions))
        )

    if metrics.bmi < 16.5 or metrics.bmi >= 30.0:
        high_risk_reasons.append(
            reasons_dict["bmi_extreme"].format(bmi=metrics.bmi, cat=metrics.bmi_category)
        )
    elif metrics.bmi_category_code != "normal":
        moderate_reasons.append(
            reasons_dict["bmi_borderline"].format(bmi=metrics.bmi, cat=metrics.bmi_category)
        )

    if data.age < 15 or data.age >= 70:
        high_risk_reasons.append(reasons_dict["age_boundary"].format(age=data.age))

    if data.sleep_hours < 4.5 or data.sleep_hours > 12.0:
        high_risk_reasons.append(reasons_dict["poor_sleep"].format(sleep=data.sleep_hours))
    elif data.sleep_hours < 6.0:
        moderate_reasons.append(reasons_dict["poor_sleep"].format(sleep=data.sleep_hours))

    if data.steps_per_day < 1500 and metrics.total_screen_hours >= 11.0:
        high_risk_reasons.append(
            reasons_dict["low_steps"].format(steps=data.steps_per_day)
            + " "
            + reasons_dict["high_screen"].format(hrs=metrics.total_screen_hours)
        )
    else:
        if data.steps_per_day < 4500:
            moderate_reasons.append(reasons_dict["low_steps"].format(steps=data.steps_per_day))
        if metrics.total_screen_hours >= 7.5:
            moderate_reasons.append(
                reasons_dict["high_screen"].format(hrs=metrics.total_screen_hours)
            )

    if metrics.water_deficit_liters >= 0.8:
        moderate_reasons.append(
            reasons_dict["low_water"].format(
                water=data.water_liters, rec=metrics.recommended_water_liters
            )
        )

    category: DoctorCategory
    if high_risk_reasons:
        category = "CONSULT_REQUIRED"
        badge_color = "red"
        safety_mode = "SAFE_BASELINE_ONLY"
        why_list = high_risk_reasons + moderate_reasons
    elif moderate_reasons:
        category = "OPTIONAL_GUIDANCE"
        badge_color = "amber"
        safety_mode = "MODERATE_GUIDED"
        why_list = moderate_reasons
    else:
        category = "NOT_NEEDED"
        badge_color = "green"
        safety_mode = "FULL_PLAN"
        why_list = [
            reasons_dict["healthy_all"].format(
                bmi=metrics.bmi,
                water=data.water_liters,
                steps=data.steps_per_day,
                sleep=data.sleep_hours,
            )
        ]

    tpl = templates[category]
    return DoctorConsultationReport(
        category=category,
        category_title=tpl["category_title"],
        badge_color=badge_color,
        urgency_level=tpl["urgency_level"],
        ai_diet_safety_mode=safety_mode,
        summary=tpl["summary"],
        why_this_category=why_list,
        doctor_help_guidance=tpl["doctor_help_guidance"],
        recommended_specialist=tpl["recommended_specialist"],
        suggested_questions=tpl["suggested_questions"],
        suggested_checks=tpl["suggested_checks"],
        disclaimer=templates["disclaimer"],
    )
