"""Gemini free-tier AI service with compact fast JSON schema, 15s timeout, and multilingual fallback."""

from __future__ import annotations

import json
import os
import re
from datetime import datetime, timezone
from typing import Any

from google import genai
from google.genai import types
from pydantic import BaseModel

from app.health_engine import compute_metrics, evaluate_doctor_triage
from app.schemas import (
    AnalysisResponse,
    DayTemplate,
    DeterministicMetrics,
    DoctorConsultationReport,
    GeneratedDietPlan,
    GroceryGroup,
    HabitAuditItem,
    HealthInput,
    LanguageCode,
    MealSlot,
    WeekPlan,
)

LANGUAGE_DIRECTIVES: dict[LanguageCode, tuple[str, str]] = {
    "en": ("English", "Clear, friendly Indian-context English"),
    "ta": (
        "Tamil (தமிழ்)",
        "Natural Tamil script (தமிழ் எழுத்துகள்) for all food names, explanations, and doctor advice.",
    ),
    "hi": (
        "Hindi (हिन्दी)",
        "Natural Hindi Devanagari script (देवनागरी) for all food names, explanations, and doctor advice.",
    ),
    "ml": (
        "Malayalam (മലയാളം)",
        "Natural Malayalam script (മലയാളം) for all food names, explanations, and doctor advice.",
    ),
    "te": (
        "Telugu (తెలుగు)",
        "Natural Telugu script (తెలుగు) for all food names, explanations, and doctor advice.",
    ),
    "kn": (
        "Kannada (ಕನ್ನಡ)",
        "Natural Kannada script (ಕನ್ನಡ) for all food names, explanations, and doctor advice.",
    ),
}

FREE_TIER_MODEL_CHAIN = [
    "gemini-3.5-flash-lite",
    "gemini-3.6-flash",
    "gemini-3.8-flash",
    "gemini-4-hydrogen",
]


class _WeekThemeMeta(BaseModel):
    week_number: int
    theme_title: str
    focus_summary: str


class _CompactAIPlan(BaseModel):
    """Compact 7-day master schema (~4x fewer output tokens so Gemini replies in seconds)."""

    plan_title: str
    executive_summary: str
    past_week_audit: list[str]
    habit_comparison: list[HabitAuditItem]
    neuro_screen_strategy: list[str]
    hobby_fitness_synergy: str
    week_themes: list[_WeekThemeMeta]
    seven_day_meals: list[DayTemplate]
    grocery_list: list[GroceryGroup]
    doctor_notes: DoctorConsultationReport


def _extract_json_payload(raw_text: str) -> dict[str, Any]:
    cleaned = raw_text.strip()
    fence_match = re.search(r"```(?:json)?\s*(\{.*\})\s*```", cleaned, re.DOTALL)
    if fence_match:
        cleaned = fence_match.group(1)
    return json.loads(cleaned)


def _build_system_prompt(
    data: HealthInput,
    metrics: DeterministicMetrics,
    triage: DoctorConsultationReport,
) -> str:
    lang_name, script_rule = LANGUAGE_DIRECTIVES[data.output_language]
    safety_directive = (
        "CRITICAL SAFETY RULE: Deterministic triage is CONSULT_REQUIRED (SAFE_BASELINE_ONLY). "
        "DO NOT prescribe aggressive calorie deficits, fasting, or intense workouts. "
        "Provide ONLY gentle home-cooked meals, hydration, screen breaks, and light walking pending doctor clearance."
        if triage.category == "CONSULT_REQUIRED"
        else "Provide a practical, varied 7-day rotating home-cooked meal plan tailored to their 1-week food log and hobby."
    )

    return f"""You are Neuro Diet AI, a preventive wellness and digital-lifestyle nutrition planner.

LANGUAGE_RULES:
- Understand inputs in English, Tamil, Hindi, Malayalam, Telugu, Kannada, or mixed transliteration.
- Output ALL text values strictly in {lang_name}. {script_rule}
- Keep ALL JSON keys in English.

SAFETY RULES:
- {safety_directive}
- Mandatory Doctor Triage Category: {triage.category} ({triage.ai_diet_safety_mode}). Do NOT downgrade it.

CONCISE OUTPUT RULES (FOR FAST GENERATION):
- Keep descriptions concise (max 12 words per meal item).
- `week_themes`: exactly 4 items (week_number 1..4) showing progressive monthly focus.
- `seven_day_meals`: ALL 7 days (Monday through Sunday localized in {lang_name}), each with 5 concise meal slots (Wake-up, Breakfast, Lunch, Evening Snack, Light Dinner). Vary meals across days!
- `habit_comparison`: 5 items (Hydration, Daily Steps, Screen Balance, Sleep, Meal Quality) scored 0..100.
- `grocery_list`: 3 groups.
- Target calories: ~{metrics.target_calories_kcal} kcal/day (or maintenance {metrics.tdee_kcal} kcal if SAFE_BASELINE_ONLY).
"""


def _build_user_prompt(
    data: HealthInput,
    metrics: DeterministicMetrics,
    triage: DoctorConsultationReport,
) -> str:
    return (
        f"Profile: {data.profile_alias}, Age {data.age}, {data.gender}, {data.height_cm}cm, {data.weight_kg}kg, "
        f"BMI {metrics.bmi} ({metrics.bmi_category_code}), TDEE {metrics.tdee_kcal} kcal.\n"
        f"Diet: {data.diet_preference}, Goal: {data.goal}, Hobby: {data.hobby}.\n"
        f"Water: {data.water_liters}L (Rec {metrics.recommended_water_liters}L), Steps: {data.steps_per_day}/day, Sleep: {data.sleep_hours}h.\n"
        f"Screen (hrs): Phone {data.screen_usage.phone_hours}, Laptop {data.screen_usage.laptop_hours}, "
        f"TV {data.screen_usage.tv_hours}, Tablet {data.screen_usage.tablet_hours} (Total {metrics.total_screen_hours}h).\n"
        f"Conditions: {', '.join(data.medical_conditions) if data.medical_conditions else 'None'}.\n"
        f"1-Week Food Log: {data.weekly_food_habits}\n"
        f"Triage: {triage.category} ({'; '.join(triage.why_this_category)})"
    )


def _expand_compact_plan(
    compact: _CompactAIPlan,
    data: HealthInput,
    metrics: DeterministicMetrics,
    triage: DoctorConsultationReport,
) -> GeneratedDietPlan:
    """Expand the 7-day master AI output into a progressive 4-week timetable."""
    safe_kcal = metrics.tdee_kcal if triage.category == "CONSULT_REQUIRED" else metrics.target_calories_kcal
    base_steps = max(3500, min(10000, data.steps_per_day + 1500))
    if triage.category == "CONSULT_REQUIRED":
        base_steps = max(2500, min(5500, data.steps_per_day + 500))

    base_days = compact.seven_day_meals[:7]
    themes = compact.week_themes[:4]
    while len(themes) < 4:
        n = len(themes) + 1
        themes.append(
            _WeekThemeMeta(
                week_number=n,
                theme_title=f"Week {n}",
                focus_summary="Progressive nutrition, hydration, and screen-break consistency.",
            )
        )

    weeks: list[WeekPlan] = []
    for wk_idx, meta in enumerate(themes, start=1):
        step_goal = min(11000, base_steps + (wk_idx - 1) * (400 if triage.category != "CONSULT_REQUIRED" else 150))
        screen_cap = round(max(3.0, metrics.total_screen_hours - wk_idx * 0.5), 1)
        # Rotate meal items subtly across weeks while preserving day labels in order
        rotated_days: list[DayTemplate] = []
        n_days = len(base_days)
        for d_idx, day in enumerate(base_days):
            meal_donor = base_days[(d_idx + wk_idx - 1) % n_days] if n_days > 0 else day
            rotated_days.append(
                DayTemplate(
                    day_label=day.day_label,
                    meals=meal_donor.meals if wk_idx > 1 else day.meals,
                    hobby_movement_task=day.hobby_movement_task,
                    screen_detox_rule=day.screen_detox_rule,
                )
            )
        weeks.append(
            WeekPlan(
                week_number=wk_idx,
                theme_title=meta.theme_title,
                focus_summary=meta.focus_summary,
                daily_calorie_target=safe_kcal,
                daily_water_target_liters=metrics.recommended_water_liters,
                daily_steps_target=step_goal,
                max_recreational_screen_hours=screen_cap,
                days=rotated_days,
            )
        )

    full_plan = GeneratedDietPlan(
        plan_title=compact.plan_title,
        executive_summary=compact.executive_summary,
        past_week_audit=compact.past_week_audit,
        habit_comparison=compact.habit_comparison,
        neuro_screen_strategy=compact.neuro_screen_strategy,
        hobby_fitness_synergy=compact.hobby_fitness_synergy,
        weeks=weeks,
        grocery_list=compact.grocery_list,
        doctor_notes=compact.doctor_notes,
    )
    return _merge_doctor_safety(full_plan, triage)


def _merge_doctor_safety(
    ai_plan: GeneratedDietPlan,
    deterministic_triage: DoctorConsultationReport,
) -> GeneratedDietPlan:
    """Enforce deterministic triage category, color, safety mode, and disclaimer."""
    ai_doc = ai_plan.doctor_notes
    merged_doc = DoctorConsultationReport(
        category=deterministic_triage.category,
        category_title=deterministic_triage.category_title,
        badge_color=deterministic_triage.badge_color,
        urgency_level=deterministic_triage.urgency_level,
        ai_diet_safety_mode=deterministic_triage.ai_diet_safety_mode,
        summary=ai_doc.summary or deterministic_triage.summary,
        why_this_category=(
            ai_doc.why_this_category
            if ai_doc.why_this_category
            else deterministic_triage.why_this_category
        ),
        doctor_help_guidance=(
            ai_doc.doctor_help_guidance or deterministic_triage.doctor_help_guidance
        ),
        recommended_specialist=(
            ai_doc.recommended_specialist or deterministic_triage.recommended_specialist
        ),
        suggested_questions=(
            ai_doc.suggested_questions
            if ai_doc.suggested_questions
            else deterministic_triage.suggested_questions
        ),
        suggested_checks=(
            ai_doc.suggested_checks
            if ai_doc.suggested_checks
            else deterministic_triage.suggested_checks
        ),
        disclaimer=deterministic_triage.disclaimer,
    )
    ai_plan.doctor_notes = merged_doc
    return ai_plan


def _call_gemini(
    api_key: str,
    model_name: str,
    system_prompt: str,
    user_prompt: str,
) -> _CompactAIPlan:
    # 15s HTTP timeout + single attempt prevents 2-minute hanging on blocked/slow networks
    client = genai.Client(
        api_key=api_key,
        http_options=types.HttpOptions(
            timeout=15000,
            retry_options=types.HttpRetryOptions(attempts=1),
        ),
    )
    config = types.GenerateContentConfig(
        systemInstruction=system_prompt,
        temperature=0.4,
        maxOutputTokens=4096,
        responseMimeType="application/json",
        responseSchema=_CompactAIPlan,
    )
    response = client.models.generate_content(
        model=model_name,
        contents=user_prompt,
        config=config,
    )
    if getattr(response, "parsed", None) is not None:
        return _CompactAIPlan.model_validate(response.parsed)
    payload = _extract_json_payload(response.text or "")
    return _CompactAIPlan.model_validate(payload)


def _is_non_retryable_error(error_msg: str) -> bool:
    upper = error_msg.upper()
    markers = ("API_KEY", "PERMISSION_DENIED", "UNAUTHENTICATED", "401", "403", "INVALID_ARGUMENT", "TIMED OUT", "TIMEOUT")
    return any(m in upper for m in markers)


def _localized_fallback_plan(
    data: HealthInput,
    metrics: DeterministicMetrics,
    triage: DoctorConsultationReport,
) -> GeneratedDietPlan:
    """Rich offline multilingual 4-week x 7-day diet timetable + doctor report."""
    lang = data.output_language
    is_veg = data.diet_preference in ("veg", "vegan")
    safe_kcal = metrics.tdee_kcal if triage.category == "CONSULT_REQUIRED" else metrics.target_calories_kcal
    base_steps = max(3500, min(10000, data.steps_per_day + 1500))
    if triage.category == "CONSULT_REQUIRED":
        base_steps = max(2500, min(5500, data.steps_per_day + 500))

    water_score = min(100, round((data.water_liters / max(0.5, metrics.recommended_water_liters)) * 100))
    step_score = min(100, round((data.steps_per_day / 8000) * 100))
    screen_score = max(10, 100 - round((metrics.total_screen_hours / 12.0) * 90))
    sleep_score = min(100, round((data.sleep_hours / 8.0) * 100))

    if lang == "ta":
        return _build_tamil_fallback(data, metrics, triage, is_veg, safe_kcal, base_steps, water_score, step_score, screen_score, sleep_score)
    if lang == "hi":
        return _build_hindi_fallback(data, metrics, triage, is_veg, safe_kcal, base_steps, water_score, step_score, screen_score, sleep_score)
    if lang in ("ml", "te", "kn"):
        return _build_regional_fallback(lang, data, metrics, triage, is_veg, safe_kcal, base_steps, water_score, step_score, screen_score, sleep_score)
    return _build_english_fallback(data, metrics, triage, is_veg, safe_kcal, base_steps, water_score, step_score, screen_score, sleep_score)


def _rotate_list(items: list[str], shift: int) -> list[str]:
    n = len(items)
    return [items[(i + shift) % n] for i in range(n)]


def _build_english_fallback(
    data: HealthInput,
    metrics: DeterministicMetrics,
    triage: DoctorConsultationReport,
    is_veg: bool,
    safe_kcal: int,
    base_steps: int,
    water_score: int,
    step_score: int,
    screen_score: int,
    sleep_score: int,
) -> GeneratedDietPlan:
    day_names = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

    wake_menu = [
        "Warm water + 4 soaked almonds + 1 walnut",
        "Jeera-infused warm water + 1 tsp soaked chia seeds",
        "Lemon-mint warm water + 4 soaked almonds",
        "Plain warm water + 2 soaked walnuts + 1 date",
        "Cinnamon-ginger warm water + 5 soaked almonds",
        "Coconut water or lemon water + 1 seasonal fruit",
        "Tulsi herbal warm water + 4 almonds + 2 raisins",
    ]
    bf_menu = (
        [
            "3 Steamed Idli + Sambar & Mint Chutney (or Vegetable Oats)",
            "Vegetable Poha with Peanuts + 1 cup Curd",
            "2 Ragi / Millet Dosa + Tomato Chutney + Sambar",
            "Moong Dal Chilla (2) + Green Chutney + 1 Apple",
            "Vegetable Upma with Roasted Chana + Buttermilk",
            "2 Methi Paratha + Low-fat Curd (or Oats Porridge)",
            "Pesarattu (Green Moong Dosa) + Ginger Chutney",
        ]
        if is_veg
        else [
            "2 Boiled Eggs + 2 Idli with Sambar (or Egg Bhurji + Toast)",
            "Vegetable Poha + 2 Egg Whites Omelette",
            "2 Ragi Dosa + Sambar + 1 Boiled Egg",
            "Moong Dal Chilla (2) or 2-Egg Spinach Scramble + 1 Apple",
            "Oats Porridge with Seeds + 2 Boiled Eggs",
            "2 Stuffed Paratha + Curd (or Grilled Paneer/Egg Sandwich)",
            "Pesarattu + Chutney + 1 cup Milk/Buttermilk",
        ]
    )
    lunch_menu = (
        [
            "2 Phulka + 1 cup Brown Rice + Toor Dal + Bhindi + Cucumber Salad",
            "1 cup Hand-pounded Rice + Rajma/Chole + Stir-fry Cabbage + Curd",
            "Millet Khichdi + Roasted Papad + Carrot-Beetroot Raita",
            "2 Jowar/Wheat Roti + Palak Paneer + Sprouts Salad",
            "1 cup Rice + Sambar + Poriyal (Beans/Carrot) + Buttermilk",
            "2 Phulka + Chana Masala + Mixed Greens + Curd",
            "Lemon/Tomato Rice (1 cup) + Veg Kurma + Fresh Salad",
        ]
        if is_veg
        else [
            "2 Phulka + 1 cup Rice + Grilled Chicken/Fish (120g) + Dal + Salad",
            "1 cup Rice + Egg Curry (2 eggs) + Spinach Stir-fry + Curd",
            "Millet Khichdi + Grilled Fish/Paneer + Cucumber Raita",
            "2 Phulka + Chicken/Soya Keema + Mixed Veg + Buttermilk",
            "1 cup Rice + Fish/Dal Curry + Beans Poriyal + Salad",
            "2 Phulka + Egg Bhurji + Dal Tadka + Green Salad",
            "Home-style Chicken/Veg Pulao (light oil) + Cucumber Raita",
        ]
    )
    snack_menu = [
        "Roasted Makhana (1 bowl) + Green Tea",
        "Sprouts Chaat with Lemon & Onion + Unsweetened Tea",
        "1 Guava/Orange + 10 Roasted Peanuts",
        "Spiced Buttermilk (Chaas) + Roasted Chana",
        "1 Banana or Papaya bowl + Herbal Tea",
        "Boiled Sweet Corn with Pepper + Lemon Water",
        "1 Handful Almonds/Walnuts + Mint Tea",
    ]
    dinner_menu = (
        [
            "Moong Dal Soup + 2 Phulka + Lauki/Bottle Gourd Sabzi",
            "2 Steamed Idli + Vegetable Sambar (light, oil-free)",
            "Mixed Veg & Lentil Soup + Grilled Paneer (80g)",
            "1.5 cup Vegetable Daliya (Broken Wheat Khichdi) + Curd",
            "2 Besan Chilla + Mint Chutney + Steamed Broccoli/Beans",
            "Clear Tomato-Carrot Soup + 2 Phulka + Veg Stir-fry",
            "Light Oats & Vegetable Khichdi + Warm Turmeric Milk (unsweetened)",
        ]
        if is_veg
        else [
            "Vegetable Soup + Grilled Fish/Chicken (100g) + 1 Phulka",
            "2 Boiled Egg Salad + 2 Steamed Idli with Sambar",
            "Chicken/Lentil Clear Soup + Stir-fried Greens + 1 Phulka",
            "Egg Bhurji (2 eggs) + 2 Phulka + Cucumber Slices",
            "2 Besan Chilla or Grilled Chicken Wrap + Mint Chutney",
            "Tomato-Veg Soup + 100g Grilled Fish/Paneer + Salad",
            "Light Vegetable Khichdi + Boiled Egg White + Warm Milk",
        ]
    )

    week_themes = [
        ("Week 1: Hydration & Meal-Timing Reset", "Replace irregular snacks with 7 days of balanced home meals and steady water checkpoints."),
        ("Week 2: Protein & Fiber Upgrade", "Boost satiety across all 7 days with rotating dals, millets, veggies, and clean protein."),
        ("Week 3: Screen-Break & Step Progression", "Combine daily meal rhythm with 20-20-20 eye breaks and hobby-based movement."),
        ("Week 4: Sustainable Long-Term Lifestyle", "Maintain your 7-day rotation effortlessly with mindful portions and digital sunset."),
    ]

    weeks: list[WeekPlan] = []
    for wk_idx, (title, focus) in enumerate(week_themes, start=1):
        step_goal = min(11000, base_steps + (wk_idx - 1) * (400 if triage.category != "CONSULT_REQUIRED" else 150))
        screen_cap = round(max(3.0, metrics.total_screen_hours - wk_idx * 0.5), 1)

        wakes = _rotate_list(wake_menu, wk_idx - 1)
        bfs = _rotate_list(bf_menu, wk_idx - 1)
        lunches = _rotate_list(lunch_menu, wk_idx - 1)
        snacks = _rotate_list(snack_menu, wk_idx - 1)
        dinners = _rotate_list(dinner_menu, wk_idx - 1)

        days: list[DayTemplate] = []
        for d_idx, d_name in enumerate(day_names):
            days.append(
                DayTemplate(
                    day_label=d_name,
                    meals=[
                        MealSlot(slot_name="Wake-up Hydration", time_window="06:45 - 07:15", meal_items=wakes[d_idx], portion_guide="300 ml + nuts", approx_kcal=70, neuro_hydration_tip="Avoid checking phone for first 20 mins after waking."),
                        MealSlot(slot_name="Breakfast", time_window="08:00 - 08:45", meal_items=bfs[d_idx], portion_guide="1 balanced plate", approx_kcal=round(safe_kcal * 0.25), neuro_hydration_tip="Drink 1 glass water 15 mins before breakfast."),
                        MealSlot(slot_name="Lunch", time_window="13:00 - 13:45", meal_items=lunches[d_idx], portion_guide="50% veg, 25% protein, 25% carbs", approx_kcal=round(safe_kcal * 0.35), neuro_hydration_tip="Eat away from laptop/TV for better digestion."),
                        MealSlot(slot_name="Evening Snack", time_window="16:45 - 17:30", meal_items=snacks[d_idx], portion_guide="1 small bowl + 1 cup", approx_kcal=round(safe_kcal * 0.14), neuro_hydration_tip="Do 5 mins eye & neck stretch (20-20-20 rule)."),
                        MealSlot(slot_name="Light Dinner", time_window="19:45 - 20:30", meal_items=dinners[d_idx], portion_guide="Light portion, 2h pre-sleep", approx_kcal=round(safe_kcal * 0.22), neuro_hydration_tip="Digital Sunset: stop Phone & TV 45 mins before sleep."),
                    ],
                    hobby_movement_task=f"{d_name}: 25-30 mins screen-free '{data.hobby}' + 10-min walk after dinner.",
                    screen_detox_rule=f"Cap leisure screens at {screen_cap} hrs; stand & stretch 2 mins every 45 mins.",
                )
            )

        weeks.append(
            WeekPlan(
                week_number=wk_idx,
                theme_title=title,
                focus_summary=focus,
                daily_calorie_target=safe_kcal,
                daily_water_target_liters=metrics.recommended_water_liters,
                daily_steps_target=step_goal,
                max_recreational_screen_hours=screen_cap,
                days=days,
            )
        )

    return GeneratedDietPlan(
        plan_title=f"1-Month Neuro Diet & Lifestyle Plan ({data.profile_alias})",
        executive_summary=(
            f"Based on your 1-week food habits, BMI ({metrics.bmi}), {data.steps_per_day} daily steps, and "
            f"{metrics.total_screen_hours} hrs/day total screen exposure, this 4-week (28-day rotating) timetable "
            f"provides varied daily meals, {metrics.recommended_water_liters} L/day hydration, and screen breaks paired with '{data.hobby}'."
        ),
        past_week_audit=[
            f"Reviewed 1-week food log: '{data.weekly_food_habits}'",
            f"Hydration gap: currently {data.water_liters} L/day vs target {metrics.recommended_water_liters} L/day.",
            f"Screen breakdown: Phone {data.screen_usage.phone_hours}h, Laptop {data.screen_usage.laptop_hours}h, TV {data.screen_usage.tv_hours}h, Tablet {data.screen_usage.tablet_hours}h.",
            f"Activity & recovery: {data.steps_per_day} steps/day and {data.sleep_hours} hrs sleep factored into weekly progression.",
        ],
        habit_comparison=[
            HabitAuditItem(habit_area="Hydration", current_status=f"{data.water_liters} L/day", target_status=f"{metrics.recommended_water_liters} L/day", score_current=water_score, score_target=95),
            HabitAuditItem(habit_area="Daily Movement", current_status=f"{data.steps_per_day} steps", target_status=f"{max(base_steps + 1000, data.steps_per_day)} steps", score_current=step_score, score_target=90),
            HabitAuditItem(habit_area="Screen Balance", current_status=f"{metrics.total_screen_hours} hrs/day", target_status=f"{max(3.5, round(metrics.total_screen_hours - 2.0, 1))} hrs/day", score_current=screen_score, score_target=85),
            HabitAuditItem(habit_area="Sleep Recovery", current_status=f"{data.sleep_hours} hrs/night", target_status="7.5 - 8.0 hrs/night", score_current=sleep_score, score_target=92),
            HabitAuditItem(habit_area="Meal Variety & Protein", current_status="1-week baseline", target_status="7-day rotating home meals", score_current=58, score_target=92),
        ],
        neuro_screen_strategy=[
            "Apply the 20-20-20 eye rule during Laptop/Phone work (every 20 mins, look 20 ft away for 20 sec).",
            "Keep Phone & TV off during meals so hunger/satiety signals work properly.",
            "Set a 45-minute pre-sleep 'Digital Sunset' to protect deep sleep and morning focus.",
        ],
        hobby_fitness_synergy=f"Swap 30 minutes of evening scrolling with '{data.hobby}' plus a 10-minute brisk walk to lower screen fatigue.",
        weeks=weeks,
        grocery_list=[
            GroceryGroup(category="Grains & Millets", items=["Hand-pounded / Brown Rice", "Whole Wheat Atta", "Ragi / Millet Flour", "Oats & Poha"]),
            GroceryGroup(category="Proteins", items=["Toor, Moong & Chana Dal", "Rajma / Chickpeas / Sprouts", "Curd & Paneer" if is_veg else "Eggs, Fish/Chicken + Dal", "Almonds & Walnuts"]),
            GroceryGroup(category="Vegetables & Fruits", items=["Spinach, Beans, Bhindi, Lauki", "Cucumber, Tomato, Carrot, Beetroot", "Lemons, Mint, Ginger", "Guava, Apple, Papaya, Banana"]),
        ],
        doctor_notes=triage,
    )



def _build_tamil_fallback(
    data: HealthInput,
    metrics: DeterministicMetrics,
    triage: DoctorConsultationReport,
    is_veg: bool,
    safe_kcal: int,
    base_steps: int,
    water_score: int,
    step_score: int,
    screen_score: int,
    sleep_score: int,
) -> GeneratedDietPlan:
    day_names = ["திங்கள்", "செவ்வாய்", "புதன்", "வியாழன்", "வெள்ளி", "சனி", "ஞாயிறு"]

    wake_menu = [
        "வெதுவெதுப்பான நீர் + 4 ஊறவைத்த பாதாம் + 1 வால்நட்",
        "சீரக நீர் + 1 தேக்கரண்டி ஊறவைத்த சியா விதைகள்",
        "எலுமிச்சை-புதினா நீர் + 4 ஊறவைத்த பாதாம்",
        "வெதுவெதுப்பான நீர் + 2 வால்நட் + 1 பேரீச்சம்பழம்",
        "இஞ்சி-இலவங்கப்பட்டை நீர் + 5 பாதாம்",
        "இளநீர் அல்லது எலுமிச்சை நீர் + 1 பருவகால பழம்",
        "துளசி வெதுவெதுப்பான நீர் + 4 பாதாம் + 2 உலர் திராட்சை",
    ]
    bf_menu = (
        [
            "3 இட்லி + சாம்பார் & புதினா சட்னி (அல்லது காய்கறி ஓட்ஸ்)",
            "காய்கறி அவல் உப்புமா (போஹா) + 1 கப் தயிர்",
            "2 ராகி / கம்பு தோசை + தக்காளி சட்னி + சாம்பார்",
            "2 பாசிப்பருப்பு அடை (சீலா) + கொத்தமல்லி சட்னி + 1 ஆப்பிள்",
            "காய்கறி ரவை/சிறுதானிய உப்புமா + மோர்",
            "2 வெந்தய சப்பாத்தி + குறைந்த கொழுப்பு தயிர்",
            "பெசரட்டு (பச்சைப்பயறு தோசை) + இஞ்சி சட்னி",
        ]
        if is_veg
        else [
            "2 வேகவைத்த முட்டை + 2 இட்லி & சாம்பார்",
            "காய்கறி போஹா + 2 முட்டை வெள்ளைக்கரு ஆம்லெட்",
            "2 ராகி தோசை + சாம்பார் + 1 முட்டை",
            "2 பாசிப்பருப்பு அடை (அல்லது முட்டை பொரியல் + டோஸ்ட்)",
            "ஓட்ஸ் கஞ்சி + விதைகள் + 2 வேகவைத்த முட்டை",
            "2 சப்பாத்தி + தயிர் (அல்லது முட்டை சாண்ட்விச்)",
            "பச்சைப்பயறு தோசை + சட்னி + 1 கப் மோர்",
        ]
    )
    lunch_menu = (
        [
            "2 சப்பாத்தி + 1 கப் கைக்குத்தல் சாதம் + துவரம்பருப்பு + வெண்டைக்காய் பொரியல் + சாலட்",
            "1 கப் சாதம் + ராஜ்மா/சுண்டல் குழம்பு + முட்டைகோஸ் பொரியல் + தயிர்",
            "சிறுதானிய கிச்சடி + சுட்ட அப்பளம் + கேரட்-பீட்ரூட் தயிர் பச்சடி",
            "2 கம்பு/கோதுமை ரொட்டி + பாலக் பனீர் + முளைகட்டிய பயறு சாலட்",
            "1 கப் சாதம் + காய்கறி சாம்பார் + பீன்ஸ் பொரியல் + மோர்",
            "2 சப்பாத்தி + கொண்டைக்கடலை மசாலா + கீரை + தயிர்",
            "எலுமிச்சை/தக்காளி சாதம் (1 கப்) + காய்கறி குருமா + சாலட்",
        ]
        if is_veg
        else [
            "2 சப்பாத்தி + 1 கப் சாதம் + கிரில் கோழி/மீன் (120g) + பருப்பு + சாலட்",
            "1 கப் சாதம் + முட்டை குழம்பு (2 முட்டை) + கீரை பொரியல் + தயிர்",
            "சிறுதானிய கிச்சடி + மீன்/பனீர் + வெள்ளரி தயிர் பச்சடி",
            "2 சப்பாத்தி + கோழி/சோயா கீமா + காய்கறி + மோர்",
            "1 கப் சாதம் + மீன் குழம்பு / பருப்பு + பீன்ஸ் பொரியல் + சாலட்",
            "2 சப்பாத்தி + முட்டை பொரியல் + தால் + பச்சை சாலட்",
            "வீட்டு கோழி/காய்கறி புலாவ் (குறைந்த எண்ணெய்) + தயிர் பச்சடி",
        ]
    )
    snack_menu = [
        "வறுத்த மக்கானா (1 கிண்ணம்) + கிரீன் டீ",
        "முளைகட்டிய பயறு சுண்டல் + சர்க்கரை இல்லாத டீ",
        "1 கொய்யா/ஆரஞ்சு + 10 வறுத்த வேர்க்கடலை",
        "மோர் (சீரகம்/இஞ்சி) + வறுத்த கடலை",
        "1 வாழைப்பழம் அல்லது பப்பாளி + மூலிகை தேநீர்",
        "வேகவைத்த மக்காச்சோளம் + எலுமிச்சை நீர்",
        "1 கைப்பிடி பாதாம்/வால்நட் + புதினா தேநீர்",
    ]
    dinner_menu = (
        [
            "பாசிப்பருப்பு சூப் + 2 சப்பாத்தி + சுரைக்காய் கூட்டு",
            "2 இட்லி + காய்கறி சாம்பார் (எளிய இரவு உணவு)",
            "காய்கறி பருப்பு சூப் + கிரில் பனீர் (80g)",
            "1.5 கப் கோதுமை ரவை கிச்சடி + தயிர்",
            "2 கடலைமாவு அடை + புதினா சட்னி + ஆவியில் வேகவைத்த காய்கறி",
            "தக்காளி-கேரட் சூப் + 2 சப்பாத்தி + காய்கறி பொரியல்",
            "ஓட்ஸ் காய்கறி கிச்சடி + வெதுவெதுப்பான மஞ்சள் பால் (சர்க்கரையின்றி)",
        ]
        if is_veg
        else [
            "காய்கறி சூப் + கிரில் மீன்/கோழி (100g) + 1 சப்பாத்தி",
            "2 வேகவைத்த முட்டை சாலட் + 2 இட்லி & சாம்பார்",
            "கோழி/பருப்பு சூப் + கீரை + 1 சப்பாத்தி",
            "முட்டை பொரியல் (2 முட்டை) + 2 சப்பாத்தி + வெள்ளரி",
            "2 கடலைமாவு அடை அல்லது கோழி ரேப் + புதினா சட்னி",
            "தக்காளி சூப் + 100g மீன்/பனீர் + சாலட்",
            "காய்கறி கிச்சடி + முட்டை வெள்ளைக்கரு + வெதுவெதுப்பான பால்",
        ]
    )

    week_themes = [
        ("வாரம் 1: நீர் சமநிலை & 7-நாள் உணவு சீரமைப்பு", "நொறுக்குத்தீனியை நிறுத்தி 7 நாட்களும் வீட்டு உணவு மற்றும் சீரான நீரைப் பின்பற்றுதல்."),
        ("வாரம் 2: புரதம் & நார்ச்சத்து மேம்பாடு", "தினமும் மாறும் பருப்பு, சிறுதானியம் மற்றும் காய்கறி வகைகளைச் சேர்த்தல்."),
        ("வாரம் 3: திரை இடைவேளை & நடைபயிற்சி உயர்வு", "20-20-20 கண் ஓய்வு மற்றும் பொழுதுபோக்குடன் இணைந்த இயக்கம்."),
        ("வாரம் 4: நிலையான ஆரோக்கிய வாழ்க்கை", "சீரான அளவு, குறைந்த திரை நேரம் மற்றும் ஆழ்ந்த தூக்கத்தை நிலைநிறுத்தல்."),
    ]

    weeks: list[WeekPlan] = []
    for wk_idx, (title, focus) in enumerate(week_themes, start=1):
        step_goal = min(11000, base_steps + (wk_idx - 1) * (400 if triage.category != "CONSULT_REQUIRED" else 150))
        screen_cap = round(max(3.0, metrics.total_screen_hours - wk_idx * 0.5), 1)

        wakes = _rotate_list(wake_menu, wk_idx - 1)
        bfs = _rotate_list(bf_menu, wk_idx - 1)
        lunches = _rotate_list(lunch_menu, wk_idx - 1)
        snacks = _rotate_list(snack_menu, wk_idx - 1)
        dinners = _rotate_list(dinner_menu, wk_idx - 1)

        days: list[DayTemplate] = []
        for d_idx, d_name in enumerate(day_names):
            days.append(
                DayTemplate(
                    day_label=d_name,
                    meals=[
                        MealSlot(slot_name="காலை நீர்", time_window="06:45 - 07:15", meal_items=wakes[d_idx], portion_guide="300 மி.லி + பருப்புகள்", approx_kcal=70, neuro_hydration_tip="எழுந்த முதல் 20 நிமிடங்கள் போன் பார்ப்பதைத் தவிர்க்கவும்."),
                        MealSlot(slot_name="காலை உணவு", time_window="08:00 - 08:45", meal_items=bfs[d_idx], portion_guide="1 சமச்சீர் தட்டு", approx_kcal=round(safe_kcal * 0.25), neuro_hydration_tip="சாப்பிடுவதற்கு 15 நிமிடம் முன் 1 கிளாஸ் நீர் குடிக்கவும்."),
                        MealSlot(slot_name="மதிய உணவு", time_window="13:00 - 13:45", meal_items=lunches[d_idx], portion_guide="50% காய், 25% புரதம், 25% தானியம்", approx_kcal=round(safe_kcal * 0.35), neuro_hydration_tip="டிவி/லேப்டாப் பார்க்காமல் கவனத்துடன் சாப்பிடவும்."),
                        MealSlot(slot_name="மாலை சிற்றுண்டி", time_window="16:45 - 17:30", meal_items=snacks[d_idx], portion_guide="1 சிறிய கிண்ணம் + 1 கப்", approx_kcal=round(safe_kcal * 0.14), neuro_hydration_tip="20-20-20 விதிப்படி 5 நிமிடம் கண்/கழுத்து ஓய்வு."),
                        MealSlot(slot_name="இரவு உணவு", time_window="19:45 - 20:30", meal_items=dinners[d_idx], portion_guide="தூங்குவதற்கு 2 மணி முன்", approx_kcal=round(safe_kcal * 0.22), neuro_hydration_tip="தூங்குவதற்கு 45 நிமிடம் முன் போன்/டிவியை நிறுத்தவும்."),
                    ],
                    hobby_movement_task=f"{d_name}: திரையின்றி 25 நிமிடம் '{data.hobby}' + இரவு உணவுக்குப் பின் 10 நிமிடம் நடை.",
                    screen_detox_rule=f"பொழுதுபோக்கு திரை நேரம் ≤ {screen_cap} மணி; 45 நிமிடத்திற்கு ஒருமுறை எழுந்து நடக்கவும்.",
                )
            )
        weeks.append(
            WeekPlan(
                week_number=wk_idx,
                theme_title=title,
                focus_summary=focus,
                daily_calorie_target=safe_kcal,
                daily_water_target_liters=metrics.recommended_water_liters,
                daily_steps_target=step_goal,
                max_recreational_screen_hours=screen_cap,
                days=days,
            )
        )

    return GeneratedDietPlan(
        plan_title=f"1-மாத நியூரோ உணவு & ஆரோக்கியத் திட்டம் ({data.profile_alias})",
        executive_summary=(
            f"உங்கள் கடந்த 1-வார உணவு, BMI ({metrics.bmi}), {data.steps_per_day} படிகள் மற்றும் {metrics.total_screen_hours} மணி திரை நேரத்தை அடிப்படையாகக் கொண்டு, "
            f"தினமும் மாறும் 7-நாள் உணவு அட்டவணையுடன் கூடிய 4-வார திட்டம் உருவாக்கப்பட்டுள்ளது."
        ),
        past_week_audit=[
            f"ஆய்வு செய்யப்பட்ட 1-வார உணவு: '{data.weekly_food_habits[:100]}'",
            f"நீர் அளவு: {data.water_liters} L/நாள் (பரிந்துரை: {metrics.recommended_water_liters} L/நாள்).",
            f"திரை நேரம்: போன் {data.screen_usage.phone_hours}h, லேப்டாப் {data.screen_usage.laptop_hours}h, டிவி {data.screen_usage.tv_hours}h, டேப் {data.screen_usage.tablet_hours}h.",
            f"படிகள் ({data.steps_per_day}) மற்றும் தூக்கம் ({data.sleep_hours} மணி) ஆகியவை திட்டத்தில் சேர்க்கப்பட்டுள்ளன.",
        ],
        habit_comparison=[
            HabitAuditItem(habit_area="நீர் அருந்துதல்", current_status=f"{data.water_liters} L", target_status=f"{metrics.recommended_water_liters} L", score_current=water_score, score_target=95),
            HabitAuditItem(habit_area="தினசரி நடை", current_status=f"{data.steps_per_day}", target_status=f"{base_steps + 1000}", score_current=step_score, score_target=90),
            HabitAuditItem(habit_area="திரை சமநிலை", current_status=f"{metrics.total_screen_hours}h", target_status=f"{max(3.5, round(metrics.total_screen_hours - 2.0, 1))}h", score_current=screen_score, score_target=85),
            HabitAuditItem(habit_area="தூக்கம்", current_status=f"{data.sleep_hours}h", target_status="7.5 - 8.0h", score_current=sleep_score, score_target=92),
            HabitAuditItem(habit_area="உணவு வகை", current_status="கடந்த வாரம்", target_status="7-நாள் மாறும் வீட்டு உணவு", score_current=58, score_target=92),
        ],
        neuro_screen_strategy=[
            "20-20-20 கண் பாதுகாப்பு விதியைக் கடைப்பிடிக்கவும்.",
            "உணவு நேரத்தில் போன் மற்றும் டிவியை அணைத்து வைக்கவும்.",
            "தூங்குவதற்கு 45 நிமிடம் முன்பு 'டிஜிட்டல் சன்செட்' கடைப்பிடிக்கவும்.",
        ],
        hobby_fitness_synergy=f"மாலை நேர போன் பயன்பாட்டிற்குப் பதிலாக '{data.hobby}' மற்றும் 10 நிமிட நடையை இணையுங்கள்.",
        weeks=weeks,
        grocery_list=[
            GroceryGroup(category="தானியங்கள்", items=["கைக்குத்தல் அரிசி", "முழு கோதுமை மாவு", "ராகி / கம்பு", "ஓட்ஸ் & அவல்"]),
            GroceryGroup(category="புரதம்", items=["துவரம், பாசி, கடலைப் பருப்பு", "முளைகட்டிய பயறு", "தயிர் & பனீர்" if is_veg else "முட்டை, மீன்/கோழி + பருப்பு", "பாதாம் & வால்நட்"]),
            GroceryGroup(category="காய்கறி & பழங்கள்", items=["கீரை, வெண்டைக்காய், பீன்ஸ், சுரைக்காய்", "வெள்ளரி, தக்காளி, கேரட்", "எலுமிச்சை, புதினா, இஞ்சி", "கொய்யா, ஆப்பிள், பப்பாளி"]),
        ],
        doctor_notes=triage,
    )



def _build_hindi_fallback(
    data: HealthInput,
    metrics: DeterministicMetrics,
    triage: DoctorConsultationReport,
    is_veg: bool,
    safe_kcal: int,
    base_steps: int,
    water_score: int,
    step_score: int,
    screen_score: int,
    sleep_score: int,
) -> GeneratedDietPlan:
    day_names = ["सोमवार", "मंगलवार", "बुधवार", "गुरुवार", "शुक्रवार", "शनिवार", "रविवार"]

    wake_menu = [
        "गुनगुना पानी + 4 भीगे बादाम + 1 अखरोट",
        "जीरा पानी + 1 चम्मच भीगे चिया सीड्स",
        "नींबू-पुदीना गुनगुना पानी + 4 भीगे बादाम",
        "सादा गुनगुना पानी + 2 अखरोट + 1 खजूर",
        "दालचीनी-अदरक पानी + 5 भीगे बादाम",
        "नारियल पानी या नींबू पानी + 1 मौसमी फल",
        "तुलसी पानी + 4 बादाम + 2 किशमिश",
    ]
    bf_menu = (
        [
            "3 इडली + सांभर व पुदीना चटनी (या वेज ओट्स)",
            "मूंगफली के साथ वेज पोहा + 1 कटोरी दही",
            "2 रागी / मिलेट डोसा + टमाटर चटनी + सांभर",
            "2 मूंग दाल चीला + हरी चटनी + 1 सेब",
            "वेज उपमा + भुना चना + छाछ",
            "2 मेथी पराठा + कम वसा वाला दही",
            "पेसरट्टू (मूंग डोसा) + अदरक चटनी",
        ]
        if is_veg
        else [
            "2 उबले अंडे + 2 इडली व सांभर",
            "वेज पोहा + 2 एग व्हाइट ऑमलेट",
            "2 रागी डोसा + सांभर + 1 उबला अंडा",
            "2 मूंग दाल चीला (या अंडा भुर्जी + टोस्ट)",
            "ओट्स दलिया + बीज + 2 उबले अंडे",
            "2 पराठा + दही (या एग/पनीर सैंडविच)",
            "मूंग डोसा + चटनी + 1 गिलास छाछ",
        ]
    )
    lunch_menu = (
        [
            "2 फुल्का + 1 कप ब्राउन चावल + अरहर दाल + भिंडी + खीरा सलाद",
            "1 कप चावल + राजमा/छोले + पत्तागोभी सब्जी + दही",
            "मिलेट खिचड़ी + भुना पापड़ + गाजर-चुकंदर रायता",
            "2 ज्वार/गेहूं रोटी + पालक पनीर + अंकुरित सलाद",
            "1 कप चावल + सांभर + बीन्स-गाजर सब्जी + छाछ",
            "2 फुल्का + चना मसाला + हरी पत्तेदार सब्जी + दही",
            "नींबू/टमाटर चावल (1 कप) + वेज कोरमा + सलाद",
        ]
        if is_veg
        else [
            "2 फुल्का + 1 कप चावल + ग्रिल्ड चिकन/मछली (120g) + दाल + सलाद",
            "1 कप चावल + अंडा करी (2 अंडे) + पालक सब्जी + दही",
            "मिलेट खिचड़ी + ग्रिल्ड मछली/पनीर + खीरा रायता",
            "2 फुल्का + चिकन/सोया कीमा + मिक्स वेज + छाछ",
            "1 कप चावल + मछली/दाल करी + बीन्स सब्जी + सलाद",
            "2 फुल्का + अंडा भुर्जी + दाल तड़का + हरा सलाद",
            "घर का बना चिकन/वेज पुलाव (कम तेल) + रायता",
        ]
    )
    snack_menu = [
        "भुना मखाना (1 कटोरी) + ग्रीन टी",
        "नींबू के साथ अंकुरित चाट + बिना चीनी चाय",
        "1 अमरूद/संतरा + 10 भुनी मूंगफली",
        "जीरा-पुदीना छाछ + भुना चना",
        "1 केला या पपीता कटोरी + हर्बल चाय",
        "उबला स्वीट कॉर्न + नींबू पानी",
        "1 मुट्ठी बादाम/अखरोट + पुदीना चाय",
    ]
    dinner_menu = (
        [
            "मूंग दाल सूप + 2 फुल्का + लौकी सब्जी",
            "2 इडली + हल्का वेज सांभर",
            "मिक्स वेज-दाल सूप + ग्रिल्ड पनीर (80g)",
            "1.5 कप वेज दलिया खिचड़ी + दही",
            "2 बेसन चीला + पुदीना चटनी + उबली सब्जियां",
            "टमाटर-गाजर सूप + 2 फुल्का + वेज स्टिर-फ्राई",
            "हल्की ओट्स वेज खिचड़ी + बिना चीनी हल्दी दूध",
        ]
        if is_veg
        else [
            "वेज सूप + ग्रिल्ड मछली/चिकन (100g) + 1 फुल्का",
            "2 उबले अंडे का सलाद + 2 इडली सांभर",
            "चिकन/दाल सूप + हरी सब्जी + 1 फुल्का",
            "अंडा भुर्जी (2 अंडे) + 2 फुल्का + खीरा",
            "2 बेसन चीला या चिकन रैप + हरी चटनी",
            "टमाटर सूप + 100g मछली/पनीर + सलाद",
            "वेज खिचड़ी + एग व्हाइट + गुनगुना दूध",
        ]
    )

    week_themes = [
        ("सप्ताह 1: पानी व 7-दिन भोजन सुधार", "अनियमित स्नैक्स हटाकर पूरे 7 दिन घर का संतुलित भोजन और पानी तय करें।"),
        ("सप्ताह 2: प्रोटीन व फाइबर अपग्रेड", "हर दिन अलग-अलग दाल, मिलेट, सब्जियों व प्रोटीन का रोटेशन।"),
        ("सप्ताह 3: स्क्रीन ब्रेक व कदम वृद्धि", "20-20-20 आई-रूल और अपनी हॉबी के साथ सक्रिय मूवमेंट जोड़ें।"),
        ("सप्ताह 4: स्थायी स्वस्थ जीवनशैली", "संतुलित मात्रा, कम स्क्रीन थकान और अच्छी नींद को पक्का करें।"),
    ]

    weeks: list[WeekPlan] = []
    for wk_idx, (title, focus) in enumerate(week_themes, start=1):
        step_goal = min(11000, base_steps + (wk_idx - 1) * (400 if triage.category != "CONSULT_REQUIRED" else 150))
        screen_cap = round(max(3.0, metrics.total_screen_hours - wk_idx * 0.5), 1)

        wakes = _rotate_list(wake_menu, wk_idx - 1)
        bfs = _rotate_list(bf_menu, wk_idx - 1)
        lunches = _rotate_list(lunch_menu, wk_idx - 1)
        snacks = _rotate_list(snack_menu, wk_idx - 1)
        dinners = _rotate_list(dinner_menu, wk_idx - 1)

        days: list[DayTemplate] = []
        for d_idx, d_name in enumerate(day_names):
            days.append(
                DayTemplate(
                    day_label=d_name,
                    meals=[
                        MealSlot(slot_name="सुबह पानी", time_window="06:45 - 07:15", meal_items=wakes[d_idx], portion_guide="300 मिली + मेवे", approx_kcal=70, neuro_hydration_tip="उठने के पहले 20 मिनट फोन देखने से बचें।"),
                        MealSlot(slot_name="नाश्ता", time_window="08:00 - 08:45", meal_items=bfs[d_idx], portion_guide="1 संतुलित प्लेट", approx_kcal=round(safe_kcal * 0.25), neuro_hydration_tip="नाश्ते से 15 मिनट पहले 1 गिलास पानी पिएं।"),
                        MealSlot(slot_name="दोपहर भोजन", time_window="13:00 - 13:45", meal_items=lunches[d_idx], portion_guide="50% सब्जी, 25% प्रोटीन, 25% अनाज", approx_kcal=round(safe_kcal * 0.35), neuro_hydration_tip="लैपटॉप या टीवी से दूर शांत बैठकर खाएं।"),
                        MealSlot(slot_name="शाम स्नैक", time_window="16:45 - 17:30", meal_items=snacks[d_idx], portion_guide="1 छोटी कटोरी + 1 कप", approx_kcal=round(safe_kcal * 0.14), neuro_hydration_tip="आंखों व गर्दन के लिए 20-20-20 नियम से 5 मिनट ब्रेक लें।"),
                        MealSlot(slot_name="हल्का रात्रि भोजन", time_window="19:45 - 20:30", meal_items=dinners[d_idx], portion_guide="सोने से 2 घंटे पहले", approx_kcal=round(safe_kcal * 0.22), neuro_hydration_tip="सोने से 45 मिनट पहले फोन व टीवी बंद कर दें।"),
                    ],
                    hobby_movement_task=f"{d_name}: बिना स्क्रीन 25 मिनट '{data.hobby}' + रात के खाने के बाद 10 मिनट सैर।",
                    screen_detox_rule=f"अतिरिक्त स्क्रीन समय ≤ {screen_cap} घंटे रखें; हर 45 मिनट में 2 मिनट स्ट्रेच करें।",
                )
            )
        weeks.append(
            WeekPlan(
                week_number=wk_idx,
                theme_title=title,
                focus_summary=focus,
                daily_calorie_target=safe_kcal,
                daily_water_target_liters=metrics.recommended_water_liters,
                daily_steps_target=step_goal,
                max_recreational_screen_hours=screen_cap,
                days=days,
            )
        )

    return GeneratedDietPlan(
        plan_title=f"1-माह न्यूरो डाइट व स्वास्थ्य योजना ({data.profile_alias})",
        executive_summary=(
            f"आपके 1-सप्ताह के भोजन, BMI ({metrics.bmi}), {data.steps_per_day} दैनिक कदम और {metrics.total_screen_hours} घंटे स्क्रीन उपयोग के आधार पर "
            f"यह 4-सप्ताह का 7-दिन रोटेटिंग टाइमटेबल तैयार किया गया है।"
        ),
        past_week_audit=[
            f"समीक्षित 1-सप्ताह भोजन विवरण: '{data.weekly_food_habits[:100]}'",
            f"पानी का स्तर: {data.water_liters} L/दिन (लक्ष्य: {metrics.recommended_water_liters} L/दिन)।",
            f"स्क्रीन समय: फोन {data.screen_usage.phone_hours}h, लैपटॉप {data.screen_usage.laptop_hours}h, टीवी {data.screen_usage.tv_hours}h, टैब {data.screen_usage.tablet_hours}h।",
            f"कदम ({data.steps_per_day}) और नींद ({data.sleep_hours} घंटे) को योजना में जोड़ा गया है।",
        ],
        habit_comparison=[
            HabitAuditItem(habit_area="पानी", current_status=f"{data.water_liters} L", target_status=f"{metrics.recommended_water_liters} L", score_current=water_score, score_target=95),
            HabitAuditItem(habit_area="दैनिक कदम", current_status=f"{data.steps_per_day}", target_status=f"{base_steps + 1000}", score_current=step_score, score_target=90),
            HabitAuditItem(habit_area="स्क्रीन संतुलन", current_status=f"{metrics.total_screen_hours}h", target_status=f"{max(3.5, round(metrics.total_screen_hours - 2.0, 1))}h", score_current=screen_score, score_target=85),
            HabitAuditItem(habit_area="नींद", current_status=f"{data.sleep_hours}h", target_status="7.5 - 8.0h", score_current=sleep_score, score_target=92),
            HabitAuditItem(habit_area="भोजन विविधता", current_status="पिछला सप्ताह", target_status="7-दिन रोटेटिंग घर का भोजन", score_current=58, score_target=92),
        ],
        neuro_screen_strategy=[
            "20-20-20 नेत्र नियम का पालन करें।",
            "भोजन करते समय फोन और टीवी बंद रखें।",
            "सोने से 45 मिनट पहले 'डिजिटल सनसेट' लागू करें।",
        ],
        hobby_fitness_synergy=f"शाम के अतिरिक्त फोन समय को '{data.hobby}' और 10 मिनट की सैर से बदलें।",
        weeks=weeks,
        grocery_list=[
            GroceryGroup(category="अनाज व मिलेट", items=["ब्राउन/हाथ कुटा चावल", "गेहूं आटा", "रागी / ज्वार", "ओट्स व पोहा"]),
            GroceryGroup(category="प्रोटीन", items=["अरहर, मूंग, चना दाल", "राजमा / अंकुरित चना", "दही व पनीर" if is_veg else "अंडे, मछली/चिकन + दाल", "बादाम व अखरोट"]),
            GroceryGroup(category="सब्जियां व फल", items=["पालक, भिंडी, बीन्स, लौकी", "खीरा, टमाटर, गाजर", "नींबू, पुदीना, अदरक", "अमरूद, सेब, पपीता"]),
        ],
        doctor_notes=triage,
    )


_REGIONAL_PACKS: dict[str, dict[str, Any]] = {
    "ml": {
        "days": ["തിങ്കൾ", "ചൊവ്വ", "ബുധൻ", "വ്യാഴം", "വെള്ളി", "ശനി", "ഞായർ"],
        "slots": [
            ("രാവിലെ ഉണരുമ്പോൾ", "6:30 AM", "1 ഗ്ലാസ്", 70, "250ml ചെറുചൂടുവെള്ളത്തോടൊപ്പം"),
            ("പ്രഭാതഭക്ഷണം", "8:15 AM", "മിതമായ അളവ്", 360, "പ്രഭാതഭക്ഷണത്തിൽ സ്ക്രീൻ ഒഴിവാക്കുക"),
            ("ഉച്ചഭക്ഷണം", "1:15 PM", "1 സന്തുലിത പ്ലേറ്റ്", 480, "ഭക്ഷണത്തിന് 20 മിനിറ്റ് മുമ്പ് വെള്ളം കുടിക്കുക"),
            ("വൈകുന്നേരം ലഘുഭക്ഷണം", "4:45 PM", "1 ചെറിയ ബൗൾ", 170, "20-20-20 നേത്ര വിശ്രമ ഇടവേള"),
            ("രാത്രി ഭക്ഷണം", "7:45 PM", "ലഘു അളവ്", 350, "ഉറങ്ങുന്നതിന് 45 മിനിറ്റ് മുമ്പ് ഡിജിറ്റൽ സൺസെറ്റ്"),
        ],
        "wake": [
            "ചെറുചൂടുവെള്ളം + 4 കുതിർത്ത ബദാം + 1 വാൾനട്ട്",
            "ജീരകവെള്ളം + 1 ടീസ്പൂൺ ചിയ സീഡ്",
            "നാരങ്ങ-പുതിന വെള്ളം + 4 ബദാം",
            "ചൂടുവെള്ളം + 2 വാൾനട്ട് + 1 ഈന്തപ്പഴം",
            "ഇഞ്ചി-കറുവപ്പട്ട വെള്ളം + 5 ബദാം",
            "കരിക്കിൻ വെള്ളം + 1 പഴം",
            "തുളസി വെള്ളം + 4 ബദാം + 2 ഉണക്കമുന്തിരി",
        ],
        "bf_veg": [
            "3 ഇഡ്ഡലി + സാമ്പാർ & പുതിന ചട്ണി",
            "വെജിറ്റബിൾ ഉപ്പുമാവ് + പഴം",
            "2 പുട്ട് + കടലക്കറി (മിതമായ എണ്ണ)",
            "2 റാഗി ദോശ + തക്കാളി ചട്ണി",
            "2 അപ്പം + വെജിറ്റബിൾ സ്റ്റ്യൂ",
            "ഓട്സ് കഞ്ഞി + ചിയ സീഡ്",
            "ചെറുപയർ ദോശ + ഇഞ്ചി ചട്ണി",
        ],
        "bf_nonveg": [
            "2 പുഴുങ്ങിയ മുട്ട + 2 ഇഡ്ഡലി & സാമ്പാർ",
            "2 മുട്ടയുടെ വെള്ള ഓംലെറ്റ് + 2 അപ്പം",
            "2 റാഗി ദോശ + സാമ്പാർ + 1 മുട്ട",
            "ചീര-മുട്ട ചിക്കിയത് + 1 ആപ്പിൾ",
            "ഓട്സ് + 2 പുഴുങ്ങിയ മുട്ട",
            "പുട്ട് + കടല / മുട്ട കറി",
            "ചെറുപയർ ദോശ + 1 കപ്പ് പാൽ",
        ],
        "lunch_veg": [
            "മട്ട അരി (1 കപ്പ്) + പരിപ്പ് + അവിയൽ + മോര്",
            "2 ചപ്പാത്തി + രാജ്മ / കടല + സാലഡ്",
            "മില്ലറ്റ് കിച്ചടി + തൈര് പച്ചടി",
            "മട്ട അരി + സാമ്പാർ + ബീൻസ് തോരൻ + മോര്",
            "2 ചപ്പാത്തി + പാലക് പനീർ + വെള്ളരി സാലഡ്",
            "ചെറുധാന്യ ചോറ് + കടല മസാല + സാലഡ്",
            "നാരങ്ങ ചോറ് + പച്ചക്കറി കുറുമ + സാലഡ്",
        ],
        "lunch_nonveg": [
            "മട്ട അരി (1 കപ്പ്) + ഗ്രിൽഡ് മീൻ/ചിക്കൻ (120g) + പരിപ്പ് + സാലഡ്",
            "1 കപ്പ് ചോറ് + മുട്ട കറി + ചീര തോരൻ + മോര്",
            "മില്ലറ്റ് കിച്ചടി + ഗ്രിൽഡ് മീൻ + പച്ചടി",
            "2 ചപ്പാത്തി + ചിക്കൻ/സോയ + പച്ചക്കറി",
            "ചോറ് + മീൻ കറി + ബീൻസ് തോരൻ + സാലഡ്",
            "2 ചപ്പാത്തി + മുട്ട ബുർജി + പരിപ്പ്",
            "വീട്ടിലുണ്ടാക്കിയ ചിക്കൻ/വെജ് പുലാവ് + റൈത്ത",
        ],
        "snack": [
            "വറുത്ത മഖാന (1 ബൗൾ) + ഗ്രീൻ ടീ",
            "മുളപ്പിച്ച ചെറുപയർ ചാട്ട് + കട്ടൻ ചായ (മധുരമില്ലാതെ)",
            "1 പേരയ്ക്ക + 10 വറുത്ത നിലക്കടല",
            "സംഭാരം (മോര്) + വറുത്ത കടല",
            "പപ്പായ/വാഴപ്പഴം + ഹെർബൽ ടീ",
            "പുഴുങ്ങിയ ചോളം + നാരങ്ങാനീര്",
            "ബദാം/വാൾനട്ട് + പുതിന ചായ",
        ],
        "dinner_veg": [
            "ചെറുപയർ സൂപ്പ് + 2 ചപ്പാത്തി + പച്ചക്കറി",
            "2 ആവിയിൽ വേവിച്ച ഇഡ്ഡലി + സാമ്പാർ",
            "പച്ചക്കറി സൂപ്പ് + 80g പനീർ",
            "ഗോതമ്പ് നുറുക്ക് കഞ്ഞി + തൈര്",
            "2 ബേസൻ ചില്ല + പുതിന ചട്ണി",
            "തക്കാളി-കാരറ്റ് സൂപ്പ് + 2 ചപ്പാത്തി",
            "ഓട്സ് പച്ചക്കറി കിച്ചടി + മഞ്ഞൾ പാൽ",
        ],
        "dinner_nonveg": [
            "പച്ചക്കറി സൂപ്പ് + ഗ്രിൽഡ് മീൻ/ചിക്കൻ (100g) + 1 ചപ്പാത്തി",
            "2 പുഴുങ്ങിയ മുട്ട സാലഡ് + 2 ഇഡ്ഡലി",
            "ചിക്കൻ/പരിപ്പ് സൂപ്പ് + ചീര + 1 ചപ്പാത്തി",
            "മുട്ട ബുർജി + 2 ചപ്പാത്തി + വെള്ളരിക്ക",
            "ചിക്കൻ/പനീർ റാപ്പ് + പുതിന ചട്ണി",
            "തക്കാളി സൂപ്പ് + 100g ഗ്രിൽഡ് മീൻ + സാലഡ്",
            "ലഘു കിച്ചടി + പുഴുങ്ങിയ മുട്ട വെള്ള",
        ],
        "themes": [
            ("ആഴ്ച 1: ജലപാനവും സമയക്രമവും", "അനിയന്ത്രിത ലഘുഭക്ഷണങ്ങൾ മാറ്റി 7 ദിവസത്തെ വീട്ടിലെ ഭക്ഷണവും ജലപാനവും ക്രമീകരിക്കുക."),
            ("ആഴ്ച 2: പ്രോട്ടീനും നാരുകളും വർദ്ധിപ്പിക്കൽ", "പരിപ്പ്, ചെറുധാന്യങ്ങൾ, പച്ചക്കറികൾ എന്നിവയിലൂടെ ദഹനവും ഊർജ്ജവും മെച്ചപ്പെടുത്തുക."),
            ("ആഴ്ച 3: സ്ക്രീൻ ഇടവേളയും നടത്തവും", "20-20-20 നേത്ര നിയമവും ഹോബിയിലധിഷ്ഠിത നടത്തവും ദിവസേന പാലിക്കുക."),
            ("ആഴ്ച 4: സ്ഥിരമായ ആരോഗ്യ ജീവിതശൈലി", "മിതമായ അളവിലും ഡിജിറ്റൽ സൺസെറ്റിലും തുടർച്ച നിലനിർത്തുക."),
        ],
        "hobby_task": "വൈകുന്നേരം '{hobby}' ചെയ്യുക + 12 മിനിറ്റ് നടത്തം.",
        "screen_rule": "ഓരോ 20 മിനിറ്റിലും 20 സെക്കൻഡ് ദൂരേക്ക് നോക്കുക; രാത്രി സ്ക്രീൻ നിയന്ത്രണം.",
        "title": "1-മാസത്തെ ന്യൂറോ ഡയറ്റ് & ആരോഗ്യ പദ്ധതി ({alias})",
        "exec": "നിങ്ങളുടെ 1-ആഴ്ച ഭക്ഷണം, BMI ({bmi}), {steps} ചുവടുകൾ, {screen} മണിക്കൂർ സ്ക്രീൻ എന്നിവ അടിസ്ഥാനമാക്കി 4-ആഴ്ചത്തെ ടൈംടേബിൾ തയ്യാറാക്കി.",
        "audit": [
            "പരിശോധിച്ച 1-ആഴ്ച ഭക്ഷണം: '{food}'",
            "ജലപാനം: {water} L/ദിവസം (ലക്ഷ്യം: {rec} L/ദിവസം).",
            "സ്ക്രീൻ സമയം: ഫോൺ {ph}h, ലാപ്ടോപ്പ് {lap}h, ടിവി {tv}h, ടാബ് {tab}h.",
            "ചുവടുകൾ ({steps}) & ഉറക്കം ({sleep}h) എന്നിവ പ്ലാനിൽ ഉൾപ്പെടുത്തി.",
        ],
        "habits": ("ജലപാനം", "ദൈനംദിന ചുവടുകൾ", "സ്ക്രീൻ ബാലൻസ്", "ഉറക്കം", "ഭക്ഷണ വൈവിധ്യം", "കഴിഞ്ഞ ആഴ്ച", "7-ദിവസ വീട്ടിലെ ഭക്ഷണം"),
        "strategy": [
            "20-20-20 നേത്ര നിയമം പാലിക്കുക.",
            "ഭക്ഷണ സമയത്ത് ഫോണും ടിവിയും മാറ്റിവയ്ക്കുക.",
            "ഉറങ്ങുന്നതിന് 45 മിനിറ്റ് മുമ്പ് 'ഡിജിറ്റൽ സൺസെറ്റ്' പാലിക്കുക.",
        ],
        "synergy": "വൈകുന്നേരത്തെ അധിക ഫോൺ സമയം '{hobby}', 10 മിനിറ്റ് നടത്തം എന്നിവയുമായി മാറ്റുക.",
        "groceries": [
            ("ധാന്യങ്ങളും മില്ലറ്റും", ["മട്ട അരി", "ഗോതമ്പ് പൊടി", "റാഗി / തിന", "ഓട്സ്"]),
            ("പ്രോട്ടീൻ", ["തുവര, ചെറുപയർ, കടല", "തൈര് / പനീർ", "ബദാം, വാൾനട്ട്"], ["മുട്ട, മീൻ / ചിക്കൻ + പരിപ്പ്", "തൈര്", "ബദാം, വാൾനട്ട്"]),
            ("പച്ചക്കറികളും പഴങ്ങളും", ["ചീര, വെണ്ടയ്ക്ക, ബീൻസ്", "വെള്ളരി, തക്കാളി, കാരറ്റ്", "നാരങ്ങ, പുതിന, ഇഞ്ചി", "പേരയ്ക്ക, ആപ്പിൾ, പപ്പായ"]),
        ],
    },
    "te": {
        "days": ["సోమవారం", "మంగళవారం", "బుధవారం", "గురువారం", "శుక్రవారం", "శనివారం", "ఆదివారం"],
        "slots": [
            ("ఉదయం నిద్రలేవగానే", "6:30 AM", "1 గ్లాసు", 70, "250ml గోరువెచ్చని నీటితో"),
            ("అల్పాహారం", "8:15 AM", "మితమైన భాగం", 360, "అల్పాహారం సమయంలో స్క్రీన్ చూడవద్దు"),
            ("మధ్యాహ్న భోజనం", "1:15 PM", "1 సమతుల్య ప్లేట్", 480, "భోజనానికి 20 నిమిషాల ముందు నీరు త్రాగండి"),
            ("సాయంత్రం స్నాక్", "4:45 PM", "1 చిన్న బౌల్", 170, "20-20-20 కంటి విశ్రాంతి విరామం"),
            ("రాత్రి భోజనం", "7:45 PM", "తేలికపాటి భాగం", 350, "నిద్రకు 45 నిమిషాల ముందు డిజిటల్ సన్‌సెట్"),
        ],
        "wake": [
            "గోరువెచ్చని నీరు + 4 నానబెట్టిన బాదం + 1 వాల్‌నట్",
            "జీలకర్ర నీరు + 1 టీస్పూన్ చియా గింజలు",
            "నిమ్మ-పుదీనా నీరు + 4 బాదం",
            "గోరువెచ్చని నీరు + 2 వాల్‌నట్ + 1 ఖర్జూరం",
            "దాల్చిన-అల్లం నీరు + 5 బాదం",
            "కొబ్బరి నీరు + 1 సీజనల్ పండు",
            "తులసి నీరు + 4 బాదం + 2 ఎండుద్రాక్ష",
        ],
        "bf_veg": [
            "3 ఇడ్లీ + సాంబార్ & పుదీనా చట్నీ",
            "వెజిటబుల్ పోహా (అటుకులు) + పెరుగు",
            "2 రాగి దోసె + టమాటా చట్నీ",
            "2 పెసరట్టు + అల్లం చట్నీ",
            "వెజిటబుల్ ఉప్మా + మజ్జిగ",
            "2 మెంతి పరోటా + తక్కువ కొవ్వు పెరుగు",
            "ఓట్స్ ఉప్మా + మొలకలు",
        ],
        "bf_nonveg": [
            "2 ఉడికించిన గుడ్లు + 2 ఇడ్లీ & సాంబార్",
            "వెజిటబుల్ పోహా + 2 గుడ్డు తెల్లసొన ఆమ్లెట్",
            "2 రాగి దోసె + సాంబార్ + 1 గుడ్డు",
            "పెసరట్టు లేదా పాలకూర గుడ్డు స్క్రాంబుల్",
            "ఓట్స్ + 2 ఉడికించిన గుడ్లు",
            "2 పరోటా + పెరుగు / ఎగ్ శాండ్‌విచ్",
            "పెసరట్టు + చట్నీ + 1 కప్పు పాలు",
        ],
        "lunch_veg": [
            "2 పుల్కా + 1 కప్పు బ్రౌన్ రైస్ + పప్పు + బెండకాయ + సలాడ్",
            "1 కప్పు అన్నం + రాజ్మా/శనగలు + క్యాబేజీ + పెరుగు",
            "మిల్లెట్ కిచిడీ + కీరా రైతా",
            "2 జొన్న రొట్టె + పాలక్ పనీర్ + మొలకల సలాడ్",
            "1 కప్పు అన్నం + సాంబార్ + బీన్స్ కూర + మజ్జిగ",
            "2 పుల్కా + శనగల కూర + ఆకుకూరలు + పెరుగు",
            "నిమ్మకాయ అన్నం + వెజ్ కుర్మా + సలాడ్",
        ],
        "lunch_nonveg": [
            "2 పుల్కా + 1 కప్పు అన్నం + గ్రిల్డ్ చికెన్/చేప (120g) + పప్పు + సలాడ్",
            "1 కప్పు అన్నం + ఎగ్ కర్రీ + పాలకూర + పెరుగు",
            "మిల్లెట్ కిచిడీ + గ్రిల్డ్ చేప/పనీర్ + రైతా",
            "2 పుల్కా + చికెన్/సోయా కీమా + మజ్జిగ",
            "1 కప్పు అన్నం + చేపల/పప్పు కూర + బీన్స్",
            "2 పుల్కా + ఎగ్ బుర్జీ + దాల్ తడ్కా + సలాడ్",
            "ఇంటి స్టైల్ చికెన్/వెజ్ పులావ్ + రైతా",
        ],
        "snack": [
            "వేయించిన మఖానా (1 బౌల్) + గ్రీన్ టీ",
            "మొలకల చాట్ + చక్కెర లేని టీ",
            "1 జామపండు + 10 వేయించిన వేరుశెనగలు",
            "మసాలా మజ్జిగ + వేయించిన శనగలు",
            "బొప్పాయి / అరటిపండు + హెర్బల్ టీ",
            "ఉడికించిన స్వీట్ కార్న్ + నిమ్మరసం",
            "బాదం/వాల్‌నట్ + పుదీనా టీ",
        ],
        "dinner_veg": [
            "పెసరపప్పు సూప్ + 2 పుల్కా + సొరకాయ కూర",
            "2 ఆవిరి ఇడ్లీ + వెజిటబుల్ సాంబార్",
            "వెజిటబుల్ సూప్ + గ్రిల్డ్ పనీర్ (80g)",
            "1.5 కప్పు గోధుమ రవ్వ కిచిడీ + పెరుగు",
            "2 శనగపిండి చిల్లా + పుదీనా చట్నీ",
            "టమాటా-క్యారెట్ సూప్ + 2 పుల్కా",
            "తేలికపాటి ఓట్స్ కిచిడీ + పసుపు పాలు",
        ],
        "dinner_nonveg": [
            "వెజిటబుల్ సూప్ + గ్రిల్డ్ చేప/చికెన్ (100g) + 1 పుల్కా",
            "2 ఉడికించిన గుడ్ల సలాడ్ + 2 ఇడ్లీ",
            "చికెన్/పప్పు సూప్ + ఆకుకూరలు + 1 పుల్కా",
            "ఎగ్ బుర్జీ + 2 పుల్కా + కీరా ముక్కలు",
            "గ్రిల్డ్ చికెన్ రాప్ + పుదీనా చట్నీ",
            "టమాటా సూప్ + 100g గ్రిల్డ్ చేప + సలాడ్",
            "తేలికపాటి కిచిడీ + ఉడికించిన గుడ్డు తెల్లసొన",
        ],
        "themes": [
            ("వారం 1: నీరు & భోజన సమయ క్రమబద్ధీకరణ", "అనారోగ్యకరమైన స్నాక్స్ మాని 7 రోజుల ఇంటి భోజనం మరియు నీటి సమయాన్ని పాటించండి."),
            ("వారం 2: ప్రోటీన్ & ఫైబర్ పెంపు", "పప్పులు, చిరుధాన్యాలు మరియు కూరగాయలతో సంతృప్తి మరియు శక్తిని పెంచండి."),
            ("వారం 3: స్క్రీన్ విరామం & అడుగుల పెరుగుదల", "20-20-20 కంటి నియమం మరియు హాబీ ఆధారిత నడకను జతచేయండి."),
            ("వారం 4: స్థిరమైన ఆరోగ్యకర జీవనశైలి", "మితమైన ఆహార భాగాలు మరియు డిజిటల్ సన్‌సెట్‌ను సులభంగా కొనసాగించండి."),
        ],
        "hobby_task": "సాయంత్రం '{hobby}' తో పాటు 12 నిమిషాల నడక చేయండి.",
        "screen_rule": "ప్రతి 20 నిమిషాలకు 20 సెకన్ల కంటి విరామం; రాత్రి స్క్రీన్ తగ్గింపు.",
        "title": "1-నెల న్యూరో డైట్ & ఆరోగ్య ప్రణాళిక ({alias})",
        "exec": "మీ 1-వారపు ఆహారం, BMI ({bmi}), {steps} అడుగులు మరియు {screen} గంటల స్క్రీన్ సమయం ఆధారంగా 4-వారాల టైమ్‌టేబుల్ సిద్ధమైంది.",
        "audit": [
            "సమీక్షించిన 1-వారపు ఆహారం: '{food}'",
            "నీటి స్థాయి: {water} L/రోజు (లక్ష్యం: {rec} L/రోజు).",
            "స్క్రీన్ సమయం: ఫోన్ {ph}h, ల్యాప్‌టాప్ {lap}h, టీవీ {tv}h, ట్యాబ్ {tab}h.",
            "అడుగులు ({steps}) & నిద్ర ({sleep}h) ప్రణాళికలో చేర్చబడ్డాయి.",
        ],
        "habits": ("నీరు", "రోజువారీ అడుగులు", "స్క్రీన్ సమతుల్యత", "నిద్ర", "ఆహార వైవిధ్యం", "గత వారం", "7-రోజుల ఇంటి భోజనం"),
        "strategy": [
            "20-20-20 కంటి నియమాన్ని పాటించండి.",
            "భోజనం చేసేటప్పుడు ఫోన్ మరియు టీవీ దూరంగా ఉంచండి.",
            "నిద్రకు 45 నిమిషాల ముందు 'డిజిటల్ సన్‌సెట్' పాటించండి.",
        ],
        "synergy": "సాయంత్రం అదనపు ఫోన్ సమయాన్ని '{hobby}' మరియు 10 నిమిషాల నడకతో భర్తీ చేయండి.",
        "groceries": [
            ("ధాన్యాలు & మిల్లెట్స్", ["బ్రౌన్ రైస్", "గోధుమ పిండి", "రాగి / జొన్నలు", "ఓట్స్ & అటుకులు"]),
            ("ప్రోటీన్", ["కంది, పెసర, శనగపప్పు", "రాజ్మా / మొలకలు", "పెరుగు & పనీర్"], ["గుడ్లు, చేపలు/చికెన్ + పప్పులు", "పెరుగు", "బాదం & వాల్‌నట్స్"]),
            ("కూరగాయలు & పండ్లు", ["పాలకూర, బెండకాయ, బీన్స్", "కీరా, టమాటా, క్యారెట్", "నిమ్మ, పుదీనా, అల్లం", "జామ, యాపిల్, బొప్పాయి"]),
        ],
    },
    "kn": {
        "days": ["ಸೋಮವಾರ", "ಮಂಗಳವಾರ", "ಬುಧವಾರ", "ಗುರುವಾರ", "ಶುಕ್ರವಾರ", "ಶನಿವಾರ", "ಭಾನುವಾರ"],
        "slots": [
            ("ಬೆಳಿಗ್ಗೆ ಎದ್ದ ತಕ್ಷಣ", "6:30 AM", "1 ಲೋಟ", 70, "250ml ಬೆಚ್ಚಗಿನ ನೀರಿನೊಂದಿಗೆ"),
            ("ಬೆಳಗಿನ ಉಪಹಾರ", "8:15 AM", "ಮಿತ ಪ್ರಮಾಣ", 360, "ಉಪಹಾರದ ಸಮಯದಲ್ಲಿ ಸ್ಕ್ರೀನ್ ಬಳಸಬೇಡಿ"),
            ("ಮಧ್ಯಾಹ್ನದ ಊಟ", "1:15 PM", "1 ಸಮತೋಲಿತ ತಟ್ಟೆ", 480, "ಊಟಕ್ಕೆ 20 ನಿಮಿಷ ಮೊದಲು ನೀರು ಕುಡಿಯಿರಿ"),
            ("ಸಂಜೆಯ ಲಘು ಆಹಾರ", "4:45 PM", "1 ಸಣ್ಣ ಬೌಲ್", 170, "20-20-20 ಕಣ್ಣಿನ ವಿಶ್ರಾಂತಿ ವಿರಾಮ"),
            ("ರಾತ್ರಿ ಊಟ", "7:45 PM", "ಲಘು ಪ್ರಮಾಣ", 350, "ನಿದ್ರೆಗೆ 45 ನಿಮಿಷ ಮೊದಲು ಡಿಜಿಟಲ್ ಸನ್‌ಸೆಟ್"),
        ],
        "wake": [
            "ಬೆಚ್ಚಗಿನ ನೀರು + 4 ನೆನೆಸಿದ ಬಾದಾಮಿ + 1 ವಾಲ್‌ನಟ್",
            "ಜೀರಿಗೆ ನೀರು + 1 ಚಮಚ ಚಿಯಾ ಬೀಜಗಳು",
            "ನಿಂಬೆ-ಪುದೀನಾ ನೀರು + 4 ಬಾದಾಮಿ",
            "ಬೆಚ್ಚಗಿನ ನೀರು + 2 ವಾಲ್‌ನಟ್ + 1 ಖರ್ಜೂರ",
            "ದಾಲ್ಚಿನ್ನಿ-ಶುಂಠಿ ನೀರು + 5 ಬಾದಾಮಿ",
            "ಎಳನೀರು + 1 ಹಣ್ಣು",
            "ತುಳಸಿ ನೀರು + 4 ಬಾದಾಮಿ + 2 ಒಣದ್ರಾಕ್ಷಿ",
        ],
        "bf_veg": [
            "3 ಇಡ್ಲಿ + ಸಾಂಬಾರ್ & ಪುದೀನಾ ಚಟ್ನಿ",
            "ತರಕಾರಿ ಅವಲಕ್ಕಿ (ಪೋಹಾ) + ಮೊಸರು",
            "2 ರಾಗಿ ದೋಸೆ + ಟೊಮ್ಯಾಟೋ ಚಟ್ನಿ",
            "2 ಹೆಸರುಬೇಳೆ ದೋಸೆ (ಪೆಸರಟ್ಟು) + ಚಟ್ನಿ",
            "ತರಕಾರಿ ಉಪ್ಪಿಟ್ಟು + ಮಜ್ಜಿಗೆ",
            "2 ಮೆಂತ್ಯ ಪರಾಠ + ಕಡಿಮೆ ಕೊಬ್ಬಿನ ಮೊಸರು",
            "ಓಟ್ಸ್ ಉಪ್ಪಿಟ್ಟು + ಮೊಳಕೆ ಕಾಳು",
        ],
        "bf_nonveg": [
            "2 ಬೇಯಿಸಿದ ಮೊಟ್ಟೆ + 2 ಇಡ್ಲಿ & ಸಾಂಬಾರ್",
            "ತರಕಾರಿ ಅವಲಕ್ಕಿ + 2 ಮೊಟ್ಟೆ ಬಿಳಿ ಆಮ್ಲೆಟ್",
            "2 ರಾಗಿ ದೋಸೆ + ಸಾಂಬಾರ್ + 1 ಮೊಟ್ಟೆ",
            "ಪಾಲಕ್-ಮೊಟ್ಟೆ ಬುರ್ಜಿ + 1 ಸೇಬು",
            "ಓಟ್ಸ್ + 2 ಬೇಯಿಸಿದ ಮೊಟ್ಟೆ",
            "2 ಪರಾಠ + ಮೊಸರು / ಮೊಟ್ಟೆ ಸ್ಯಾಂಡ್‌ವಿಚ್",
            "ಹೆಸರುಬೇಳೆ ದೋಸೆ + ಚಟ್ನಿ + 1 ಕಪ್ ಹಾಲು",
        ],
        "lunch_veg": [
            "2 ಪುಲ್ಕ + 1 ಕಪ್ ಬ್ರೌನ್ ರೈಸ್ + ಬೇಳೆ ಸಾರು + ಬೆಂಡೆಕಾಯಿ + ಸಲಾಡ್",
            "1 ಕಪ್ ಅನ್ನ + ರಾಜ್ಮಾ/ಕಡಲೆ + ಎಲೆಕೋಸು ಪಲ್ಯ + ಮೊಸರು",
            "ಸಿರಿಧಾನ್ಯ ಕಿಚಡಿ + ಸೌತೆಕಾಯಿ ರೈತಾ",
            "2 ಜೋಳದ ರೊಟ್ಟಿ + ಪಾಲಕ್ ಪನೀರ್ + ಮೊಳಕೆ ಸಲಾಡ್",
            "1 ಕಪ್ ಅನ್ನ + ಸಾಂಬಾರ್ + ಬೀನ್ಸ್ ಪಲ್ಯ + ಮಜ್ಜಿಗೆ",
            "2 ಪುಲ್ಕ + ಚನಾ ಮಸಾಲಾ + ಸೊಪ್ಪು + ಮೊಸರು",
            "ನಿಂಬೆಹಣ್ಣಿನ ಅನ್ನ + ತರಕಾರಿ ಕುರ್ಮ + ಸಲಾಡ್",
        ],
        "lunch_nonveg": [
            "2 ಪುಲ್ಕ + 1 ಕಪ್ ಅನ್ನ + ಗ್ರಿಲ್ಡ್ ಚಿಕನ್/ಮೀನು (120g) + ಬೇಳೆ + ಸಲಾಡ್",
            "1 ಕಪ್ ಅನ್ನ + ಮೊಟ್ಟೆ ಸಾರು + ಪಾಲಕ್ ಪಲ್ಯ + ಮೊಸರು",
            "ಸಿರಿಧಾನ್ಯ ಕಿಚಡಿ + ಗ್ರಿಲ್ಡ್ ಮೀನು/ಪನೀರ್ + ರೈತಾ",
            "2 ಪುಲ್ಕ + ಚಿಕನ್/ಸೋಯಾ ಕೀಮಾ + ಮಜ್ಜಿಗೆ",
            "1 ಕಪ್ ಅನ್ನ + ಮೀನು/ಬೇಳೆ ಸಾರು + ಬೀನ್ಸ್ ಪಲ್ಯ",
            "2 ಪುಲ್ಕ + ಎಗ್ ಬುರ್ಜಿ + ದಾಲ್ ತಡ್ಕಾ + ಸಲಾಡ್",
            "ಮನೆ ಶೈಲಿಯ ಚಿಕನ್/ವೆಜ್ ಪುಲಾವ್ + ರೈತಾ",
        ],
        "snack": [
            "ಹುರಿದ ಮಖಾನಾ (1 ಬೌಲ್) + ಗ್ರೀನ್ ಟೀ",
            "ಮೊಳಕೆ ಕಾಳು ಚಾಟ್ + ಸಕ್ಕರೆ ರಹಿತ ಟೀ",
            "1 ಸೀಬೆಹಣ್ಣು + 10 ಹುರಿದ ಕಡಲೆಕಾಯಿ",
            "ಮಸಾಲಾ ಮಜ್ಜಿಗೆ + ಹುರಿದ ಕಡಲೆ",
            "ಪಪ್ಪಾಯ / ಬಾಳೆಹಣ್ಣು + ಹರ್ಬಲ್ ಟೀ",
            "ಬೇಯಿಸಿದ ಸ್ವೀಟ್ ಕಾರ್ನ್ + ನಿಂಬೆ ರಸ",
            "ಬಾದಾಮಿ/ವಾಲ್‌ನಟ್ + ಪುದೀನಾ ಟೀ",
        ],
        "dinner_veg": [
            "ಹೆಸರುಬೇಳೆ ಸೂಪ್ + 2 ಪುಲ್ಕ + ಸೋರೆಕಾಯಿ ಪಲ್ಯ",
            "2 ಇಡ್ಲಿ + ತರಕಾರಿ ಸಾಂಬಾರ್",
            "ತರಕಾರಿ ಸೂಪ್ + ಗ್ರಿಲ್ಡ್ ಪನೀರ್ (80g)",
            "1.5 ಕಪ್ ಗೋಧಿ ನುಚ್ಚು ಕಿಚಡಿ + ಮೊಸರು",
            "2 ಕಡಲೆಹಿಟ್ಟಿನ ಚಿಲ್ಲಾ + ಪುದೀನಾ ಚಟ್ನಿ",
            "ಟೊಮ್ಯಾಟೋ-ಕ್ಯಾರೆಟ್ ಸೂಪ್ + 2 ಪುಲ್ಕ",
            "ಲಘು ಓಟ್ಸ್ ತರಕಾರಿ ಕಿಚಡಿ + ಅರಿಶಿನ ಹಾಲು",
        ],
        "dinner_nonveg": [
            "ತರಕಾರಿ ಸೂಪ್ + ಗ್ರಿಲ್ಡ್ ಮೀನು/ಚಿಕನ್ (100g) + 1 ಪುಲ್ಕ",
            "2 ಬೇಯಿಸಿದ ಮೊಟ್ಟೆ ಸಲಾಡ್ + 2 ಇಡ್ಲಿ",
            "ಚಿಕನ್/ಬೇಳೆ ಸೂಪ್ + ಸೊಪ್ಪು + 1 ಪುಲ್ಕ",
            "ಎಗ್ ಬುರ್ಜಿ + 2 ಪುಲ್ಕ + ಸೌತೆಕಾಯಿ",
            "ಗ್ರಿಲ್ಡ್ ಚಿಕನ್ ರಾಪ್ + ಪುದೀನಾ ಚಟ್ನಿ",
            "ಟೊಮ್ಯಾಟೋ ಸೂಪ್ + 100g ಗ್ರಿಲ್ಡ್ ಮೀನು + ಸಲಾಡ್",
            "ಲಘು ತರಕಾರಿ ಕಿಚಡಿ + ಬೇಯಿಸಿದ ಮೊಟ್ಟೆ ಬಿಳಿ",
        ],
        "themes": [
            ("ವಾರ 1: ನೀರು & ಊಟದ ಸಮಯದ ನಿಯಂತ್ರಣ", "ಅನಿಯಮಿತ ತಿಂಡಿಗಳನ್ನು ನಿಲ್ಲಿಸಿ 7 ದಿನಗಳ ಮನೆ ಆಹಾರ ಮತ್ತು ನೀರಿನ ವೇಳಾಪಟ್ಟಿ ಪಾಲಿಸಿ."),
            ("ವಾರ 2: ಪ್ರೋಟೀನ್ & ನಾರಿನಂಶ ಹೆಚ್ಚಳ", "ಬೇಳೆಕಾಳುಗಳು, ಸಿರಿಧಾನ್ಯಗಳು ಮತ್ತು ತರಕಾರಿಗಳಿಂದ ಶಕ್ತಿ ಹಾಗೂ ಸಂತೃಪ್ತಿ ಹೆಚ್ಚಿಸಿ."),
            ("ವಾರ 3: ಸ್ಕ್ರೀನ್ ವಿರಾಮ & ಹೆಜ್ಜೆಗಳ ಪ್ರಗತಿ", "20-20-20 ಕಣ್ಣಿನ ನಿಯಮ ಮತ್ತು ಹವ್ಯಾಸ ಆಧಾರಿತ ನಡಿಗೆಯನ್ನು ಸೇರಿಸಿ."),
            ("ವಾರ 4: ಶಾಶ್ವತ ಆರೋಗ್ಯಕರ ಜೀವನಶೈಲಿ", "ಮಿತ ಆಹಾರ ಮತ್ತು ರಾತ್ರಿ ಡಿಜಿಟಲ್ ಸನ್‌ಸೆಟ್ ಅನ್ನು ಸುಲಭವಾಗಿ ಮುಂದುವರಿಸಿ."),
        ],
        "hobby_task": "ಸಂಜೆ '{hobby}' ಜೊತೆಗೆ 12 ನಿಮಿಷ ನಡಿಗೆ ಮಾಡಿ.",
        "screen_rule": "ಪ್ರತಿ 20 ನಿಮಿಷಕ್ಕೊಮ್ಮೆ 20 ಸೆಕೆಂಡ್ ದೂರ ನೋಡಿ; ರಾತ್ರಿ ಸ್ಕ್ರೀನ್ ಕಡಿಮೆ ಮಾಡಿ.",
        "title": "1-ತಿಂಗಳ ನ್ಯೂಬ್ರೈನ್ ಡಯಟ್ & ಆರೋಗ್ಯ ಯೋಜನೆ ({alias})",
        "exec": "ನಿಮ್ಮ 1-ವಾರದ ಆಹಾರ, BMI ({bmi}), {steps} ಹೆಜ್ಜೆಗಳು ಮತ್ತು {screen} ಗಂಟೆ ಸ್ಕ್ರೀನ್ ಆಧಾರದಲ್ಲಿ 4-ವಾರಗಳ ವೇಳಾಪಟ್ಟಿ ಸಿದ್ಧವಾಗಿದೆ.",
        "audit": [
            "ಪರಿಶೀಲಿಸಿದ 1-ವಾರದ ಆಹಾರ: '{food}'",
            "ನೀರಿನ ಮಟ್ಟ: {water} L/ದಿನ (ಗುರಿ: {rec} L/ದಿನ).",
            "ಸ್ಕ್ರೀನ್ ಸಮಯ: ಫೋನ್ {ph}h, ಲ್ಯಾಪ್‌ಟಾಪ್ {lap}h, ಟಿವಿ {tv}h, ಟ್ಯಾಬ್ {tab}h.",
            "ಹೆಜ್ಜೆಗಳು ({steps}) & ನಿದ್ರೆ ({sleep}h) ಯೋಜನೆಯಲ್ಲಿ ಸೇರಿವೆ.",
        ],
        "habits": ("ನೀರು", "ದೈನಂದಿನ ಹೆಜ್ಜೆಗಳು", "ಸ್ಕ್ರೀನ್ ಸಮತೋಲನ", "ನಿದ್ರೆ", "ಆಹಾರ ವೈವಿಧ್ಯತೆ", "ಕಳೆದ ವಾರ", "7-ದಿನಗಳ ಮನೆ ಊಟ"),
        "strategy": [
            "20-20-20 ಕಣ್ಣಿನ ನಿಯಮವನ್ನು ಪಾಲಿಸಿ.",
            "ಊಟ ಮಾಡುವಾಗ ಫೋನ್ ಮತ್ತು ಟಿವಿ ದೂರವಿಡಿ.",
            "ನಿದ್ರೆಗೆ 45 ನಿಮಿಷ ಮೊದಲು 'ಡಿಜಿಟಲ್ ಸನ್‌ಸೆಟ್' ಪಾಲಿಸಿ.",
        ],
        "synergy": "ಸಂಜೆಯ ಹೆಚ್ಚುವರಿ ಫೋನ್ ಸಮಯವನ್ನು '{hobby}' ಮತ್ತು 10 ನಿಮಿಷ ನಡಿಗೆಯೊಂದಿಗೆ ಬದಲಿಸಿ.",
        "groceries": [
            ("ಧಾನ್ಯಗಳು & ಸಿರಿಧಾನ್ಯ", ["ಬ್ರೌನ್ ರೈಸ್", "ಗೋಧಿ ಹಿಟ್ಟು", "ರಾಗಿ / ಜೋಳ", "ಓಟ್ಸ್ & ಅವಲಕ್ಕಿ"]),
            ("ಪ್ರೋಟೀನ್", ["ತೊಗರಿ, ಹೆಸರು, ಕಡಲೆ ಬೇಳೆ", "ರಾಜ್ಮಾ / ಮೊಳಕೆ ಕಾಳು", "ಮೊಸರು & ಪನೀರ್"], ["ಮೊಟ್ಟೆ, ಮೀನು/ಚಿಕನ್ + ಬೇಳೆ", "ಮೊಸರು", "ಬಾದಾಮಿ & ವಾಲ್‌ನಟ್"]),
            ("ತರಕಾರಿ & ಹಣ್ಣುಗಳು", ["ಪಾಲಕ್, ಬೆಂಡೆಕಾಯಿ, ಬೀನ್ಸ್", "ಸೌತೆಕಾಯಿ, ಟೊಮ್ಯಾಟೋ, ಕ್ಯಾರೆಟ್", "ನಿಂಬೆ, ಪುದೀನಾ, ಶುಂಠಿ", "ಸೀಬೆ, ಸೇಬು, ಪಪ್ಪಾಯ"]),
        ],
    },
}


def _build_regional_fallback(
    lang: str,
    data: HealthInput,
    metrics: DeterministicMetrics,
    triage: DoctorConsultationReport,
    is_veg: bool,
    safe_kcal: int,
    base_steps: int,
    water_score: int,
    step_score: int,
    screen_score: int,
    sleep_score: int,
) -> GeneratedDietPlan:
    pack = _REGIONAL_PACKS[lang]
    bf_src = pack["bf_veg"] if is_veg else pack["bf_nonveg"]
    ln_src = pack["lunch_veg"] if is_veg else pack["lunch_nonveg"]
    dn_src = pack["dinner_veg"] if is_veg else pack["dinner_nonveg"]
    slots = pack["slots"]

    weeks: list[WeekPlan] = []
    for wk_idx, (title, focus) in enumerate(pack["themes"], start=1):
        step_goal = min(11000, base_steps + (wk_idx - 1) * (400 if triage.category != "CONSULT_REQUIRED" else 150))
        screen_cap = round(max(3.0, metrics.total_screen_hours - wk_idx * 0.5), 1)
        wakes = _rotate_list(pack["wake"], wk_idx - 1)
        bfs = _rotate_list(bf_src, wk_idx - 1)
        lunches = _rotate_list(ln_src, wk_idx - 1)
        snacks = _rotate_list(pack["snack"], wk_idx - 1)
        dinners = _rotate_list(dn_src, wk_idx - 1)

        days = []
        for d_idx, day_name in enumerate(pack["days"]):
            menus = [wakes[d_idx], bfs[d_idx], lunches[d_idx], snacks[d_idx], dinners[d_idx]]
            meals = [
                MealSlot(
                    slot_name=slots[s_i][0],
                    time_window=slots[s_i][1],
                    meal_items=menus[s_i],
                    portion_guide=slots[s_i][2],
                    approx_kcal=slots[s_i][3],
                    neuro_hydration_tip=slots[s_i][4],
                )
                for s_i in range(5)
            ]
            days.append(
                DayTemplate(
                    day_label=day_name,
                    meals=meals,
                    hobby_movement_task=pack["hobby_task"].format(hobby=data.hobby),
                    screen_detox_rule=pack["screen_rule"],
                )
            )
        weeks.append(
            WeekPlan(
                week_number=wk_idx,
                theme_title=title,
                focus_summary=focus,
                daily_calorie_target=safe_kcal,
                daily_water_target_liters=metrics.recommended_water_liters,
                daily_steps_target=step_goal,
                max_recreational_screen_hours=screen_cap,
                days=days,
            )
        )

    h = pack["habits"]
    g_groups = []
    for grp in pack["groceries"]:
        if len(grp) == 2:
            g_groups.append(GroceryGroup(category=grp[0], items=grp[1]))
        else:
            g_groups.append(GroceryGroup(category=grp[0], items=grp[1] if is_veg else grp[2]))

    return GeneratedDietPlan(
        plan_title=pack["title"].format(alias=data.profile_alias),
        executive_summary=pack["exec"].format(bmi=metrics.bmi, steps=data.steps_per_day, screen=metrics.total_screen_hours),
        past_week_audit=[
            pack["audit"][0].format(food=data.weekly_food_habits[:100]),
            pack["audit"][1].format(water=data.water_liters, rec=metrics.recommended_water_liters),
            pack["audit"][2].format(
                ph=data.screen_usage.phone_hours,
                lap=data.screen_usage.laptop_hours,
                tv=data.screen_usage.tv_hours,
                tab=data.screen_usage.tablet_hours,
            ),
            pack["audit"][3].format(steps=data.steps_per_day, sleep=data.sleep_hours),
        ],
        habit_comparison=[
            HabitAuditItem(habit_area=h[0], current_status=f"{data.water_liters} L", target_status=f"{metrics.recommended_water_liters} L", score_current=water_score, score_target=95),
            HabitAuditItem(habit_area=h[1], current_status=f"{data.steps_per_day}", target_status=f"{base_steps + 1000}", score_current=step_score, score_target=90),
            HabitAuditItem(habit_area=h[2], current_status=f"{metrics.total_screen_hours}h", target_status=f"{max(3.5, round(metrics.total_screen_hours - 2.0, 1))}h", score_current=screen_score, score_target=85),
            HabitAuditItem(habit_area=h[3], current_status=f"{data.sleep_hours}h", target_status="7.5 - 8.0h", score_current=sleep_score, score_target=92),
            HabitAuditItem(habit_area=h[4], current_status=h[5], target_status=h[6], score_current=58, score_target=92),
        ],
        neuro_screen_strategy=pack["strategy"],
        hobby_fitness_synergy=pack["synergy"].format(hobby=data.hobby),
        weeks=weeks,
        grocery_list=g_groups,
        doctor_notes=triage,
    )


def generate_health_analysis(data: HealthInput) -> AnalysisResponse:
    """Compute deterministic metrics + doctor triage, then generate plan via fast Gemini call or fallback."""
    metrics = compute_metrics(data)
    triage = evaluate_doctor_triage(data, metrics)
    timestamp = datetime.now(timezone.utc).isoformat()

    api_key = (os.getenv("GEMINI_API_KEY") or "").strip()
    requested_model = (os.getenv("GEMINI_MODEL") or "gemini-3.5-flash-lite").strip()

    if api_key:
        system_prompt = _build_system_prompt(data, metrics, triage)
        user_prompt = _build_user_prompt(data, metrics, triage)
        # Try primary model + at most 1 fast fallback model so responses never stall for minutes
        backup_model = next((m for m in FREE_TIER_MODEL_CHAIN if m != requested_model), "gemini-3.6-flash")
        models_to_try = [requested_model, backup_model]
        last_error = None

        for model_id in models_to_try:
            try:
                compact_plan = _call_gemini(api_key, model_id, system_prompt, user_prompt)
                expanded_plan = _expand_compact_plan(compact_plan, data, metrics, triage)
                return AnalysisResponse(
                    generated_at=timestamp,
                    generation_source="gemini_ai",
                    model_used=model_id,
                    input_language=data.input_language,
                    output_language=data.output_language,
                    profile_alias=data.profile_alias,
                    metrics=metrics,
                    plan=expanded_plan,
                )
            except Exception as exc:
                last_error = str(exc)
                if _is_non_retryable_error(last_error):
                    break
                continue

        fallback_plan = _localized_fallback_plan(data, metrics, triage)
        return AnalysisResponse(
            generated_at=timestamp,
            generation_source="offline_smart_fallback",
            model_used="deterministic-multilingual-engine",
            fallback_reason=f"Fast fallback active ({last_error[:140]})",
            input_language=data.input_language,
            output_language=data.output_language,
            profile_alias=data.profile_alias,
            metrics=metrics,
            plan=fallback_plan,
        )

    fallback_plan = _localized_fallback_plan(data, metrics, triage)
    return AnalysisResponse(
        generated_at=timestamp,
        generation_source="offline_smart_fallback",
        model_used="deterministic-multilingual-engine",
        fallback_reason="No GEMINI_API_KEY configured (Smart Offline Planner active).",
        input_language=data.input_language,
        output_language=data.output_language,
        profile_alias=data.profile_alias,
        metrics=metrics,
        plan=fallback_plan,
    )
