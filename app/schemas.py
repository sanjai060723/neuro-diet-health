"""Pydantic data schemas for Neuro Diet - Health."""

from typing import Literal, Optional
from pydantic import BaseModel, Field, field_validator


LanguageCode = Literal["en", "ta", "hi", "ml", "te", "kn"]
GenderType = Literal["male", "female", "other"]
DietPreference = Literal["veg", "non_veg", "eggetarian", "vegan"]
GoalType = Literal["fat_loss", "fitness_balance", "muscle_tone", "neuro_energy"]
DoctorCategory = Literal["NOT_NEEDED", "OPTIONAL_GUIDANCE", "CONSULT_REQUIRED"]


class ScreenUsage(BaseModel):
    phone_hours: float = Field(default=3.0, ge=0.0, le=24.0)
    laptop_hours: float = Field(default=4.0, ge=0.0, le=24.0)
    tv_hours: float = Field(default=1.0, ge=0.0, le=24.0)
    tablet_hours: float = Field(default=0.5, ge=0.0, le=24.0)

    @property
    def total_hours(self) -> float:
        return round(
            self.phone_hours + self.laptop_hours + self.tv_hours + self.tablet_hours,
            2,
        )


class HealthInput(BaseModel):
    profile_alias: str = Field(default="Guest", max_length=40)
    age: int = Field(ge=10, le=100)
    gender: GenderType = "male"
    weight_kg: float = Field(gt=20.0, le=300.0)
    height_cm: float = Field(gt=90.0, le=240.0)
    hobby: str = Field(default="Reading and music", min_length=2, max_length=200)
    water_liters: float = Field(ge=0.0, le=12.0)
    steps_per_day: int = Field(ge=0, le=60000)
    screen_usage: ScreenUsage = Field(default_factory=ScreenUsage)
    sleep_hours: float = Field(default=7.0, ge=2.0, le=16.0)
    diet_preference: DietPreference = "veg"
    goal: GoalType = "fitness_balance"
    medical_conditions: list[str] = Field(default_factory=list)
    weekly_food_habits: str = Field(min_length=5, max_length=3000)
    input_language: LanguageCode = "en"
    output_language: LanguageCode = "en"

    @field_validator("hobby", "weekly_food_habits", mode="after")
    @classmethod
    def require_non_blank(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("Input cannot be blank.")
        return stripped

    @field_validator("medical_conditions", mode="before")
    @classmethod
    def clean_conditions(cls, value: list[str] | None) -> list[str]:
        if not value:
            return []
        return [item.strip() for item in value if item and item.strip()]


class DeterministicMetrics(BaseModel):
    bmi: float
    bmi_category: str
    bmi_category_code: Literal["underweight", "normal", "overweight", "obese"]
    bmr_kcal: int
    tdee_kcal: int
    target_calories_kcal: int
    recommended_water_liters: float
    water_deficit_liters: float
    total_screen_hours: float
    screen_risk_level: Literal["low", "moderate", "high", "critical"]
    neuro_strain_score: int  # 0 (best) to 100 (highest strain)
    wellness_score: int      # 0 to 100
    ideal_weight_min_kg: float
    ideal_weight_max_kg: float
    activity_level_label: str


class DoctorConsultationReport(BaseModel):
    category: DoctorCategory
    category_title: str
    badge_color: Literal["green", "amber", "red"]
    urgency_level: str
    ai_diet_safety_mode: Literal["FULL_PLAN", "MODERATE_GUIDED", "SAFE_BASELINE_ONLY"]
    summary: str
    why_this_category: list[str]
    doctor_help_guidance: str
    recommended_specialist: str
    suggested_questions: list[str]
    suggested_checks: list[str]
    disclaimer: str


class MealSlot(BaseModel):
    slot_name: str
    time_window: str
    meal_items: str
    portion_guide: str
    approx_kcal: int
    neuro_hydration_tip: str


class DayTemplate(BaseModel):
    day_label: str
    meals: list[MealSlot]
    hobby_movement_task: str
    screen_detox_rule: str


class WeekPlan(BaseModel):
    week_number: int
    theme_title: str
    focus_summary: str
    daily_calorie_target: int
    daily_water_target_liters: float
    daily_steps_target: int
    max_recreational_screen_hours: float
    days: list[DayTemplate]


class HabitAuditItem(BaseModel):
    habit_area: str
    current_status: str
    target_status: str
    score_current: int  # 0..100
    score_target: int   # 0..100


class GroceryGroup(BaseModel):
    category: str
    items: list[str]


class GeneratedDietPlan(BaseModel):
    plan_title: str
    executive_summary: str
    past_week_audit: list[str]
    habit_comparison: list[HabitAuditItem]
    neuro_screen_strategy: list[str]
    hobby_fitness_synergy: str
    weeks: list[WeekPlan]
    grocery_list: list[GroceryGroup]
    doctor_notes: DoctorConsultationReport


class AnalysisResponse(BaseModel):
    generated_at: str
    generation_source: Literal["gemini_ai", "offline_smart_fallback"]
    model_used: str
    fallback_reason: Optional[str] = None
    input_language: LanguageCode
    output_language: LanguageCode
    profile_alias: str
    metrics: DeterministicMetrics
    plan: GeneratedDietPlan
