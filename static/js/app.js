import { UI_STRINGS } from "./translations.js";
import { renderHabitComparisonBars, renderScreenDonut } from "./charts.js";

const MEAL_SWAP_BANK = {
  en: [
    ["3 Steamed Idli + Sambar", "2 Ragi Dosa + Mint Chutney", "Vegetable Oats Upma + Curd"],
    ["2 Phulka + Dal + Sabzi + Salad", "1 cup Brown Rice + Rajma + Curd", "Millet Khichdi + Raita"],
    ["Roasted Makhana + Green Tea", "Sprouts Chaat + Buttermilk", "1 Guava + 10 Roasted Peanuts"],
    ["Moong Dal Soup + 2 Phulka", "2 Besan Chilla + Mint Chutney", "Vegetable Daliya Khichdi + Curd"],
  ],
  ta: [
    ["3 இட்லி + சாம்பார்", "2 ராகி தோசை + புதினா சட்னி", "காய்கறி ஓட்ஸ் உப்புமா + தயிர்"],
    ["2 சப்பாத்தி + பருப்பு + பொரியல்", "1 கப் கைக்குத்தல் சாதம் + ராஜ்மா + தயிர்", "சிறுதானிய கிச்சடி + பச்சடி"],
    ["வறுத்த மக்கானா + கிரீன் டீ", "முளைகட்டிய பயறு சுண்டல் + மோர்", "1 கொய்யா + வறுத்த வேர்க்கடலை"],
    ["பாசிப்பருப்பு சூப் + 2 சப்பாத்தி", "2 கடலைமாவு அடை + சட்னி", "கோதுமை ரவை கிச்சடி + தயிர்"],
  ],
  hi: [
    ["3 इडली + सांभर", "2 रागी डोसा + पुदीना चटनी", "वेज ओट्स उपमा + दही"],
    ["2 फुल्का + दाल + सब्जी + सलाद", "1 कप ब्राउन चावल + राजमा + दही", "मिलेट खिचड़ी + रायता"],
    ["भुना मखाना + ग्रीन टी", "अंकुरित चाट + छाछ", "1 अमरूद + भुनी मूंगफली"],
    ["मूंग दाल सूप + 2 फुल्का", "2 बेसन चीला + हरी चटनी", "वेज दलिया खिचड़ी + दही"],
  ],
  ml: [
    ["3 ഇഡ്ഡലി + സാമ്പാർ", "2 റാഗി ദോശ + പുതിന ചട്ണി", "ഓട്സ് ഉപ്പുമാവ് + തൈര്"],
    ["2 ചപ്പാത്തി + പരിപ്പ് + പച്ചക്കറി", "1 കപ്പ് മട്ട അരി + കടല + തൈര്", "മില്ലറ്റ് കിച്ചടി + പച്ചടി"],
    ["വറുത്ത മഖാന + ഗ്രീൻ ടീ", "മുളപ്പിച്ച ചെറുപയർ ചാട്ട് + മോര്", "1 പേരയ്ക്ക + വറുത്ത നിലക്കടല"],
    ["ചെറുപയർ സൂപ്പ് + 2 ചപ്പാത്തി", "2 ബേസൻ ചില്ല + പുതിന ചട്ണി", "ഗോതമ്പ് കഞ്ഞി + തൈര്"],
  ],
  te: [
    ["3 ఇడ్లీ + సాంబార్", "2 రాగి దోసె + పుదీనా చట్నీ", "ఓట్స్ ఉప్మా + పెరుగు"],
    ["2 పుల్కా + పప్పు + కూర + సలాడ్", "1 కప్పు బ్రౌన్ రైస్ + రాజ్మా + పెరుగు", "మిల్లెట్ కిచిడీ + రైతా"],
    ["వేయించిన మఖానా + గ్రీన్ టీ", "మొలకల చాట్ + మజ్జిగ", "1 జామపండు + వేరుశెనగ"],
    ["పెసరపప్పు సూప్ + 2 పుల్కా", "2 శనగపిండి చిల్లా + చట్నీ", "గోధుమ రవ్వ కిచిడీ + పెరుగు"],
  ],
  kn: [
    ["3 ಇಡ್ಲಿ + ಸಾಂಬಾರ್", "2 ರಾಗಿ ದೋಸೆ + ಪುದೀನಾ ಚಟ್ನಿ", "ಓಟ್ಸ್ ಉಪ್ಪಿಟ್ಟು + ಮೊಸರು"],
    ["2 ಪುಲ್ಕ + ಬೇಳೆ + ಪಲ್ಯ + ಸಲಾಡ್", "1 ಕಪ್ ಬ್ರೌನ್ ರೈಸ್ + ರಾಜ್ಮಾ + ಮೊಸರು", "ಸಿರಿಧಾನ್ಯ ಕಿಚಡಿ + ರೈತಾ"],
    ["ಹುರಿದ ಮಖಾನಾ + ಗ್ರೀನ್ ಟೀ", "ಮೊಳಕೆ ಕಾಳು ಚಾಟ್ + ಮಜ್ಜಿಗೆ", "1 ಸೀಬೆಹಣ್ಣು + ಕಡಲೆಕಾಯಿ"],
    ["ಹೆಸರುಬೇಳೆ ಸೂಪ್ + 2 ಪುಲ್ಕ", "2 ಕಡಲೆಹಿಟ್ಟಿನ ಚಿಲ್ಲಾ + ಚಟ್ನಿ", "ಗೋಧಿ ನುಚ್ಚು ಕಿಚಡಿ + ಮೊಸರು"],
  ],
};

const state = {
  uiLang: "en",
  outputLang: "en",
  syncLang: true,
  lastPayload: null,
  lastResponse: null,
  activeWeek: 0,
  activeDayFilter: "all",
  wizardStep: 1,
  speaking: false,
};

const $ = (id) => document.getElementById(id);

function t(key) {
  return UI_STRINGS[state.uiLang]?.[key] ?? UI_STRINGS.en[key] ?? key;
}

function escapeHtml(text) {
  return String(text ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function switchMainTab(tabName) {
  const isHome = tabName === "home";
  $("homeTabView").classList.toggle("hidden", !isHome);
  $("plannerTabView").classList.toggle("hidden", isHome);
  $("navHomeBtn").classList.toggle("active", isHome);
  $("navPlannerBtn").classList.toggle("active", !isHome);
  window.scrollTo({ top: 0, behavior: "smooth" });
}

function applyTranslations() {
  document.querySelectorAll("[data-i18n]").forEach((el) => {
    const key = el.getAttribute("data-i18n");
    if (key) el.textContent = t(key);
  });
  document.querySelectorAll("[data-i18n-placeholder]").forEach((el) => {
    const key = el.getAttribute("data-i18n-placeholder");
    if (key) el.setAttribute("placeholder", t(key));
  });
  document.documentElement.lang = state.uiLang;
  updateCockpit();
  if (state.lastResponse) {
    renderResults(state.lastResponse);
  }
}

function showStepError(msg) {
  const el = $("stepError");
  el.textContent = msg;
  el.classList.remove("hidden");
  el.scrollIntoView({ behavior: "smooth", block: "nearest" });
}

function clearStepError() {
  $("stepError").classList.add("hidden");
}

function goToStep(stepNum) {
  clearStepError();
  state.wizardStep = stepNum;
  [1, 2, 3].forEach((n) => {
    $(`wizardStep${n}`).classList.toggle("hidden", n !== stepNum);
  });
  document.querySelectorAll(".step-pill").forEach((pill) => {
    const n = Number(pill.getAttribute("data-goto-step"));
    pill.classList.toggle("active", n === stepNum);
    pill.classList.toggle("done", n < stepNum);
  });
  window.scrollTo({ top: 0, behavior: "smooth" });
}

function showWizardView() {
  stopSpeech();
  $("resultsArea").classList.add("hidden");
  $("wizardView").classList.remove("hidden");
  goToStep(1);
}

function showResultsView() {
  $("wizardView").classList.add("hidden");
  $("resultsArea").classList.remove("hidden");
  window.scrollTo({ top: 0, behavior: "smooth" });
}

function updateCockpit() {
  // 1. Live BMI Spectrum
  const rawW = $("weightKg").value.trim();
  const rawH = $("heightCm").value.trim();
  if (rawW && rawH && Number(rawW) > 0 && Number(rawH) > 0) {
    const w = Number(rawW);
    const h = Number(rawH) / 100;
    const bmi = w / (h * h);
    let label = "Normal";
    if (bmi < 18.5) label = "Underweight";
    else if (bmi < 25) label = "Healthy";
    else if (bmi < 30) label = "Overweight";
    else label = "High BMI";
    $("liveBmiValue").textContent = `${bmi.toFixed(1)} • ${label}`;
    const pct = Math.max(4, Math.min(96, ((bmi - 14) / 22) * 100));
    $("bmiMarker").style.left = `${pct}%`;

    const steps = Number($("stepsPerDay").value || 5000);
    const estWater = Math.max(2.0, w * 0.035 + (steps / 10000) * 0.4);
    $("liveWaterGoal").textContent = `${estWater.toFixed(1)} L / day`;
  } else {
    $("liveBmiValue").textContent = "—";
    $("bmiMarker").style.left = "40%";
    $("liveWaterGoal").textContent = "—";
  }

  // 2. Live Total Screen Time Bar (clean total hours only)
  const screenIds = ["phoneHours", "laptopHours", "tvHours", "tabletHours"];
  const hasAnyScreen = screenIds.some((id) => $(id).value.trim() !== "");
  const totalScreen = screenIds.reduce((acc, id) => acc + Number($(id).value || 0), 0);

  if (!hasAnyScreen) {
    $("totalScreenBadge").textContent = "—";
    $("liveScreenStack").innerHTML = "";
  } else {
    $("totalScreenBadge").textContent = `${totalScreen.toFixed(1)} hrs/day`;
    const pct = Math.min(100, Math.round((totalScreen / 16) * 100));
    const barColor =
      totalScreen <= 4 ? "#059669" : totalScreen <= 7 ? "#0284c7" : totalScreen <= 10 ? "#d97706" : "#dc2626";
    $("liveScreenStack").innerHTML =
      totalScreen > 0 ? `<div style="width:${pct}%;background:${barColor};transition:width 0.2s ease"></div>` : "";
  }

  // 3. Live 1-Week Food Pattern Highlighter
  const foodText = $("weeklyFoodHabits").value.toLowerCase();
  const tags = [];
  if (/(tea|coffee|chai|caffeine)/.test(foodText)) tags.push({ cls: "warn", text: "☕ Caffeine / Tea Noted" });
  if (/(fried|bajji|samosa|biryani|pizza|burger|parotta|fast food|biscuit|sugar|soda)/.test(foodText)) {
    tags.push({ cls: "warn", text: "⚠️ Fried / Refined Sugar" });
  }
  if (/(late|10 pm|11 pm|10:30|night noodles)/.test(foodText)) tags.push({ cls: "warn", text: "⏰ Late Dinner Pattern" });
  if (/(idli|dosa|dal|chapati|sambar|curd|fruit|salad|oats|ragi|millet)/.test(foodText)) {
    tags.push({ cls: "good", text: "✅ Home-Cooked Staples" });
  }
  if (foodText.trim().length >= 5 && tags.length === 0) {
    tags.push({ cls: "info", text: "📝 Food Log Ready for Audit" });
  }
  $("liveFoodTags").innerHTML = tags.length
    ? tags.map((tg) => `<span class="habit-tag ${tg.cls}">${escapeHtml(tg.text)}</span>`).join("")
    : `<span class="muted-text">—</span>`;
}

function validateStep(stepNum) {
  clearStepError();
  if (stepNum === 1) {
    const ageVal = $("age").value.trim();
    const genderVal = $("gender").value;
    const weightVal = $("weightKg").value.trim();
    const heightVal = $("heightCm").value.trim();
    const dietVal = $("dietPreference").value;
    const goalVal = $("goal").value;
    const hobbyVal = $("hobby").value.trim();
    if (
      !ageVal ||
      Number(ageVal) < 10 ||
      !genderVal ||
      !weightVal ||
      Number(weightVal) <= 20 ||
      !heightVal ||
      Number(heightVal) <= 90 ||
      !dietVal ||
      !goalVal ||
      hobbyVal.length < 2
    ) {
      showStepError(t("errStep1"));
      return false;
    }
    return true;
  }
  if (stepNum === 2) {
    const reqIds = [
      "waterLiters",
      "stepsPerDay",
      "sleepHours",
      "phoneHours",
      "laptopHours",
      "tvHours",
      "tabletHours",
    ];
    const allEntered = reqIds.every((id) => {
      const val = $(id).value.trim();
      return val !== "" && !Number.isNaN(Number(val)) && Number(val) >= 0;
    });
    if (!allEntered || Number($("sleepHours").value) < 2) {
      showStepError(t("errStep2"));
      return false;
    }
    return true;
  }
  if (stepNum === 3) {
    if ($("weeklyFoodHabits").value.trim().length < 5) {
      showStepError(t("errStep3"));
      return false;
    }
    return true;
  }
  return true;
}

function setChoiceGroup(groupId, hiddenInputId, value) {
  $(hiddenInputId).value = value;
  $(groupId)
    .querySelectorAll(".choice-card")
    .forEach((btn) => {
      btn.classList.toggle("active", btn.getAttribute("data-val") === value);
    });
}

function collectFormPayload() {
  const checkedConditions = Array.from(document.querySelectorAll('input[name="medCond"]:checked')).map(
    (cb) => cb.value
  );
  const customIssues = ($("customHealthIssues").value || "")
    .split(",")
    .map((s) => s.trim())
    .filter(Boolean);
  const conditions = Array.from(new Set([...checkedConditions, ...customIssues]));

  return {
    profile_alias: $("profileAlias").value.trim() || "User",
    age: Number($("age").value),
    gender: $("gender").value,
    weight_kg: Number($("weightKg").value),
    height_cm: Number($("heightCm").value),
    hobby: $("hobby").value.trim(),
    water_liters: Number($("waterLiters").value),
    steps_per_day: Number($("stepsPerDay").value),
    screen_usage: {
      phone_hours: Number($("phoneHours").value),
      laptop_hours: Number($("laptopHours").value),
      tv_hours: Number($("tvHours").value),
      tablet_hours: Number($("tabletHours").value),
    },
    sleep_hours: Number($("sleepHours").value),
    diet_preference: $("dietPreference").value,
    goal: $("goal").value,
    medical_conditions: conditions,
    weekly_food_habits: $("weeklyFoodHabits").value.trim(),
    input_language: state.uiLang,
    output_language: state.outputLang,
  };
}

async function runAnalysis(payload) {
  const btn = $("submitBtn");
  const overlay = $("analyzingOverlay");
  const stageEl = $("analyzingStageText");
  const stages = [
    "Checking body metrics & screen hours...",
    "Evaluating mandatory doctor safety triage...",
    "Auditing your 1-week food habits...",
    "Building your 4-week × 7-day diet timetable...",
  ];
  let stageIdx = 0;
  stageEl.textContent = stages[0];
  overlay.classList.remove("hidden");
  const stageTimer = setInterval(() => {
    stageIdx = (stageIdx + 1) % stages.length;
    stageEl.textContent = stages[stageIdx];
  }, 1500);

  btn.disabled = true;
  btn.textContent = t("generatingBtn");
  const controller = new AbortController();
  const fetchTimeout = setTimeout(() => controller.abort(), 35000);
  try {
    const res = await fetch("/api/analyze", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
      signal: controller.signal,
    });
    if (!res.ok) {
      const errText = await res.text();
      throw new Error(errText || `HTTP ${res.status}`);
    }
    const data = await res.json();
    state.lastPayload = payload;
    state.lastResponse = data;
    state.activeWeek = 0;
    state.activeDayFilter = "all";
    renderResults(data);
    showResultsView();
  } catch (err) {
    const msg = err.name === "AbortError" ? "Request timed out. Please try again." : err.message;
    alert(`Error: ${msg}`);
  } finally {
    clearTimeout(fetchTimeout);
    clearInterval(stageTimer);
    overlay.classList.add("hidden");
    btn.disabled = false;
    btn.textContent = t("generateBtn");
  }
}

function createRingSvg(score, color) {
  const r = 24;
  const c = 2 * Math.PI * r;
  const clamped = Math.max(0, Math.min(100, Number(score || 0)));
  const dash = (clamped / 100) * c;
  return `
    <svg viewBox="0 0 62 62" class="ring-svg" aria-hidden="true">
      <circle cx="31" cy="31" r="${r}" fill="transparent" stroke="var(--border)" stroke-width="6" />
      <circle cx="31" cy="31" r="${r}" fill="transparent" stroke="${color}" stroke-width="6"
        stroke-linecap="round" stroke-dasharray="${dash} ${c - dash}" transform="rotate(-90 31 31)" />
      <text x="31" y="35" text-anchor="middle" font-size="13" font-weight="800" fill="var(--text)">${clamped}</text>
    </svg>
  `;
}

function renderResults(data) {
  const { metrics, plan } = data;
  const isGemini = data.generation_source === "gemini_ai";

  $("sourceBadge").textContent = isGemini
    ? `${t("sourceGemini")} • ${data.model_used}`
    : `${t("sourceFallback")} • ${data.output_language.toUpperCase()}`;
  $("planTitleHeading").textContent = plan.plan_title;
  $("fallbackHint").textContent = data.fallback_reason || "";

  // Daily macro estimates from target calories
  const cal = metrics.target_calories_kcal;
  const proteinG = Math.round((cal * 0.22) / 4);
  const carbsG = Math.round((cal * 0.50) / 4);
  const fatsG = Math.round((cal * 0.28) / 9);

  $("metricsGrid").innerHTML = `
    <div class="bento-card">
      ${createRingSvg(metrics.wellness_score, "#059669")}
      <div>
        <div class="metric-label">${escapeHtml(t("metricWellness"))}</div>
        <div class="metric-val">${metrics.wellness_score}/100</div>
        <div class="metric-sub">${escapeHtml(metrics.activity_level_label)}</div>
      </div>
    </div>
    <div class="bento-card">
      ${createRingSvg(metrics.neuro_strain_score, metrics.neuro_strain_score > 60 ? "#dc2626" : "#0284c7")}
      <div>
        <div class="metric-label">${escapeHtml(t("metricNeuroStrain"))}</div>
        <div class="metric-val">${metrics.neuro_strain_score}/100</div>
        <div class="metric-sub">${metrics.total_screen_hours}h / day</div>
      </div>
    </div>
    <div class="bento-card">
      <div>
        <div class="metric-label">${escapeHtml(t("metricBmi"))}</div>
        <div class="metric-val">${metrics.bmi}</div>
        <div class="metric-sub">${escapeHtml(metrics.bmi_category)} (${metrics.ideal_weight_min_kg}-${metrics.ideal_weight_max_kg} kg)</div>
      </div>
    </div>
    <div class="bento-card">
      <div>
        <div class="metric-label">${escapeHtml(t("metricCalories"))} & ${escapeHtml(t("metricWater"))}</div>
        <div class="metric-val">${cal} kcal • ${metrics.recommended_water_liters} L</div>
        <div class="metric-sub">${escapeHtml(t("metricMacroLabel"))}: P ${proteinG}g • C ${carbsG}g • F ${fatsG}g</div>
      </div>
    </div>
  `;

  // Mandatory Doctor Consultation Card
  const doc = plan.doctor_notes;
  const docCard = $("doctorCard");
  docCard.className = `doctor-card doctor-${doc.badge_color}`;
  $("doctorCategoryTitle").textContent = doc.category_title;
  const badge = $("doctorBadge");
  badge.className = `triage-pill triage-${doc.badge_color}`;
  badge.textContent = doc.urgency_level;
  $("doctorSummary").textContent = doc.summary;
  $("doctorGuidance").textContent = doc.doctor_help_guidance;
  $("doctorSpecialist").textContent = doc.recommended_specialist;
  $("doctorDisclaimer").textContent = doc.disclaimer;

  $("doctorReasonsList").innerHTML = doc.why_this_category.map((x) => `<li>${escapeHtml(x)}</li>`).join("");
  $("doctorQuestionsList").innerHTML = doc.suggested_questions.map((x) => `<li>${escapeHtml(x)}</li>`).join("");
  $("doctorChecksList").innerHTML = doc.suggested_checks.map((x) => `<li>${escapeHtml(x)}</li>`).join("");

  renderWeekTabs(plan.weeks);
  renderWeekTimetable(plan.weeks[state.activeWeek] || plan.weeks[0]);
  renderPrintAllWeeks(plan.weeks);

  $("execSummary").textContent = plan.executive_summary;
  const screenUsage = state.lastPayload?.screen_usage || {
    phone_hours: 3,
    laptop_hours: 4,
    tv_hours: 1,
    tablet_hours: 0.5,
  };
  renderScreenDonut($("screenChartBox"), screenUsage, UI_STRINGS[state.uiLang]);
  renderHabitComparisonBars($("habitChartBox"), plan.habit_comparison);

  $("neuroStrategyList").innerHTML = plan.neuro_screen_strategy.map((x) => `<li>${escapeHtml(x)}</li>`).join("");
  $("hobbySynergyText").textContent = plan.hobby_fitness_synergy;
  $("pastWeekAuditList").innerHTML = plan.past_week_audit.map((x) => `<li>${escapeHtml(x)}</li>`).join("");

  updateSimulator();
}

function renderWeekTabs(weeks) {
  const wrap = $("weekTabs");
  wrap.innerHTML = weeks
    .map(
      (wk, idx) => `
      <button type="button" class="tab-btn ${idx === state.activeWeek ? "active" : ""}" data-week-idx="${idx}">
        ${escapeHtml(t("weekPrefix"))} ${wk.week_number}
      </button>`
    )
    .join("");

  wrap.querySelectorAll("button").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.activeWeek = Number(btn.getAttribute("data-week-idx"));
      state.activeDayFilter = "all";
      renderWeekTabs(weeks);
      renderWeekTimetable(weeks[state.activeWeek]);
    });
  });
}

function swapMealOption(dayIdx, mealIdx) {
  const week = state.lastResponse?.plan?.weeks?.[state.activeWeek];
  const meal = week?.days?.[dayIdx]?.meals?.[mealIdx];
  if (!meal) return;

  const bank = MEAL_SWAP_BANK[state.lastResponse.output_language] || MEAL_SWAP_BANK.en;
  const bankIdx = mealIdx === 1 ? 0 : mealIdx === 2 ? 1 : mealIdx === 3 ? 2 : mealIdx === 4 ? 3 : -1;
  if (bankIdx < 0) return;

  const options = bank[bankIdx];
  const currentPos = options.findIndex((opt) => meal.meal_items.includes(opt));
  const nextOption = options[(currentPos + 1) % options.length];
  meal.meal_items = nextOption;
  renderWeekTimetable(week);
  renderPrintAllWeeks(state.lastResponse.plan.weeks);
}

function renderPrintAllWeeks(weeks) {
  const container = $("printAllWeeksSection");
  if (!container || !Array.isArray(weeks) || !weeks.length) return;
  const slotIcons = ["🌅", "🍳", "🍛", "☕", "🌙"];

  container.innerHTML = weeks
    .map((week) => {
      const days = week.days || [];
      if (!days.length) return "";
      const firstMeals = days[0].meals || [];
      const headerCols = firstMeals
        .map(
          (m, idx) =>
            `<th>${slotIcons[idx % slotIcons.length]} ${escapeHtml(m.slot_name)}<br><span style="font-weight:400;opacity:0.8">${escapeHtml(m.time_window)}</span></th>`
        )
        .join("");

      const rows = days
        .map((day) => {
          const cells = (day.meals || [])
            .map(
              (m) => `
              <td>
                <div style="font-weight:600">${escapeHtml(m.meal_items)}</div>
                <div class="muted-text" style="font-size:0.72rem;margin-top:2px">${escapeHtml(m.portion_guide)} • ${escapeHtml(m.approx_kcal)} kcal</div>
              </td>`
            )
            .join("");
          return `
            <tr>
              <td class="day-cell">${escapeHtml(day.day_label)}</td>
              ${cells}
              <td>
                <div style="font-size:0.75rem">🎯 ${escapeHtml(day.hobby_movement_task)}</div>
                <div class="muted-text" style="font-size:0.72rem;margin-top:2px">📵 ${escapeHtml(day.screen_detox_rule)}</div>
              </td>
            </tr>`;
        })
        .join("");

      return `
        <div class="card print-week-block">
          <div style="display:flex;justify-content:space-between;align-items:baseline;flex-wrap:wrap;gap:8px;margin-bottom:6px">
            <h3 style="margin:0;font-size:1.02rem">${escapeHtml(week.theme_title)}</h3>
            <span class="muted-text" style="font-size:0.8rem">🔥 ${escapeHtml(week.daily_calorie_target)} kcal/day • 💧 ${escapeHtml(week.daily_water_target_liters)} L/day • 👟 ${escapeHtml(week.daily_steps_target)} steps/day • 📵 ≤ ${escapeHtml(week.max_recreational_screen_hours)} hrs</span>
          </div>
          <p class="muted-text" style="margin:0 0 8px;font-size:0.82rem">${escapeHtml(week.focus_summary)}</p>
          <div class="table-scroll">
            <table class="timetable-grid">
              <thead>
                <tr>
                  <th>Day</th>
                  ${headerCols}
                  <th>🎯 ${escapeHtml(t("hobbyTaskLabel"))} & 📵 ${escapeHtml(t("screenRuleLabel"))}</th>
                </tr>
              </thead>
              <tbody>${rows}</tbody>
            </table>
          </div>
        </div>
      `;
    })
    .join("");
}

function renderWeekTimetable(week) {
  if (!week || !week.days || !week.days.length) return;
  const slotIcons = ["🌅", "🍳", "🍛", "☕", "🌙"];
  const firstMeals = week.days[0].meals || [];

  const dayPillsHtml = `
    <div class="day-pills no-print">
      <button type="button" class="chip-btn ${state.activeDayFilter === "all" ? "selected" : ""}" data-day-filter="all">
        📅 All 7 Days Timetable
      </button>
      ${week.days
        .map(
          (d, i) => `
          <button type="button" class="chip-btn ${state.activeDayFilter === i ? "selected" : ""}" data-day-filter="${i}">
            ${escapeHtml(d.day_label)}
          </button>`
        )
        .join("")}
    </div>
  `;

  let bodyHtml = "";
  if (state.activeDayFilter === "all") {
    const headerCols = firstMeals
      .map(
        (m, idx) =>
          `<th>${slotIcons[idx % slotIcons.length]} ${escapeHtml(m.slot_name)}<br><span style="font-weight:400;opacity:0.8">${escapeHtml(m.time_window)}</span></th>`
      )
      .join("");

    const tableRows = week.days
      .map((day, dIdx) => {
        const cells = day.meals
          .map(
            (m, mIdx) => `
            <td>
              <div style="font-weight:600">${escapeHtml(m.meal_items)}</div>
              <div class="muted-text" style="font-size:0.75rem;margin-top:2px">${escapeHtml(m.portion_guide)} • ${escapeHtml(m.approx_kcal)} kcal</div>
              ${mIdx >= 1 ? `<button type="button" class="swap-mini-btn no-print" data-swap="${dIdx}-${mIdx}">🔄 Swap</button>` : ""}
            </td>`
          )
          .join("");
        return `
          <tr>
            <td class="day-cell">${escapeHtml(day.day_label)}</td>
            ${cells}
            <td>
              <div style="font-size:0.8rem">🎯 ${escapeHtml(day.hobby_movement_task)}</div>
              <div class="muted-text" style="font-size:0.75rem;margin-top:3px">📵 ${escapeHtml(day.screen_detox_rule)}</div>
            </td>
          </tr>`;
      })
      .join("");

    bodyHtml = `
      <div class="table-scroll">
        <table class="timetable-grid">
          <thead>
            <tr>
              <th>Day</th>
              ${headerCols}
              <th>🎯 ${escapeHtml(t("hobbyTaskLabel"))} & 📵 ${escapeHtml(t("screenRuleLabel"))}</th>
            </tr>
          </thead>
          <tbody>${tableRows}</tbody>
        </table>
      </div>
    `;
  } else {
    const dIdx = state.activeDayFilter;
    const day = week.days[dIdx] || week.days[0];
    const mealCards = day.meals
      .map(
        (m, mIdx) => `
        <div class="meal-card">
          <div class="meal-card-head">
            <span class="meal-slot-badge">${slotIcons[mIdx % slotIcons.length]} ${escapeHtml(m.slot_name)}</span>
            <span class="meal-time-pill">${escapeHtml(m.time_window)}</span>
          </div>
          <div class="meal-items-text">${escapeHtml(m.meal_items)}</div>
          <div class="meal-meta-row">
            <span>🍽️ ${escapeHtml(m.portion_guide)}</span>
            <strong>${escapeHtml(m.approx_kcal)} kcal</strong>
          </div>
          <div class="meal-tip">💡 ${escapeHtml(m.neuro_hydration_tip)}</div>
          ${mIdx >= 1 ? `<div><button type="button" class="swap-mini-btn no-print" data-swap="${dIdx}-${mIdx}">🔄 Swap Meal</button></div>` : ""}
        </div>`
      )
      .join("");

    bodyHtml = `
      <h3 style="margin:6px 0 10px;font-size:1.05rem">${escapeHtml(day.day_label)}</h3>
      <div class="meals-grid">${mealCards}</div>
      <div class="day-extra">
        <div class="mini-panel">
          <strong>🎯 ${escapeHtml(t("hobbyTaskLabel"))}:</strong> ${escapeHtml(day.hobby_movement_task)}
        </div>
        <div class="mini-panel">
          <strong>📵 ${escapeHtml(t("screenRuleLabel"))}:</strong> ${escapeHtml(day.screen_detox_rule)}
        </div>
      </div>
    `;
  }

  $("timetableContent").innerHTML = `
    <div style="margin-bottom:10px">
      <h3 style="margin:0">${escapeHtml(week.theme_title)}</h3>
      <p class="muted-text" style="margin:4px 0 0">${escapeHtml(week.focus_summary)}</p>
    </div>
    <div class="week-meta">
      <span>🔥 ${escapeHtml(week.daily_calorie_target)} kcal/day</span>
      <span>💧 ${escapeHtml(week.daily_water_target_liters)} L/day</span>
      <span>👟 ${escapeHtml(week.daily_steps_target)} steps/day</span>
      <span>📵 ≤ ${escapeHtml(week.max_recreational_screen_hours)} hrs screen</span>
    </div>
    ${dayPillsHtml}
    ${bodyHtml}
  `;

  $("timetableContent")
    .querySelectorAll("[data-day-filter]")
    .forEach((btn) => {
      btn.addEventListener("click", () => {
        const val = btn.getAttribute("data-day-filter");
        state.activeDayFilter = val === "all" ? "all" : Number(val);
        renderWeekTimetable(week);
      });
    });

  $("timetableContent")
    .querySelectorAll("[data-swap]")
    .forEach((btn) => {
      btn.addEventListener("click", () => {
        const [dIdx, mIdx] = btn.getAttribute("data-swap").split("-").map(Number);
        swapMealOption(dIdx, mIdx);
      });
    });
}

function updateSimulator() {
  if (!state.lastResponse) return;
  const reducePhone = Number($("simPhone").value || 0);
  const reduceLaptop = Number($("simLaptop").value || 0);
  const addSteps = Number($("simSteps").value || 0);
  const addWater = Number($("simWater").value || 0);

  $("simPhoneVal").textContent = reducePhone.toFixed(1);
  $("simLaptopVal").textContent = reduceLaptop.toFixed(1);
  $("simStepsVal").textContent = String(addSteps);
  $("simWaterVal").textContent = addWater.toFixed(2);

  const m = state.lastResponse.metrics;
  const screenDrop = Math.min(m.total_screen_hours, reducePhone + reduceLaptop);
  const strainReduction = Math.round(screenDrop * 4.5 + (addSteps / 1000) * 2.2 + addWater * 4);
  const projectedStrain = Math.max(5, m.neuro_strain_score - strainReduction);
  const projectedWellness = Math.min(99, m.wellness_score + Math.round(strainReduction * 0.65));
  const extraMonthlyKcal = Math.round(addSteps * 0.04 * 30);

  $("simResultsGrid").innerHTML = `
    <div class="bento-card">
      ${createRingSvg(projectedWellness, "#059669")}
      <div>
        <div class="metric-label">${escapeHtml(t("simProjectedWellness"))}</div>
        <div class="metric-val" style="color:var(--accent)">${projectedWellness}/100</div>
        <div class="metric-sub">Current: ${m.wellness_score}/100</div>
      </div>
    </div>
    <div class="bento-card">
      ${createRingSvg(projectedStrain, "#0284c7")}
      <div>
        <div class="metric-label">${escapeHtml(t("simProjectedStrain"))}</div>
        <div class="metric-val" style="color:var(--primary)">${projectedStrain}/100</div>
        <div class="metric-sub">Current: ${m.neuro_strain_score}/100</div>
      </div>
    </div>
    <div class="bento-card">
      <div>
        <div class="metric-label">${escapeHtml(t("simProjectedCal"))}</div>
        <div class="metric-val" style="color:var(--amber)">+${extraMonthlyKcal} kcal</div>
        <div class="metric-sub">~${(extraMonthlyKcal / 7700).toFixed(2)} kg fat-burn eq.</div>
      </div>
    </div>
  `;
}

// Audio Read-Aloud in EN / TA / HI (Full Report)
const SPEECH_LABELS = {
  en: {
    wellness: "Wellness Score",
    strain: "Neuro-Screen Strain",
    bmi: "Body Mass Index",
    caloriesWater: "Daily Target",
    doctorReport: "Mandatory Doctor Consultation Report",
    specialist: "Who to consult",
    reasons: "Why this recommendation",
    questions: "Questions to ask a doctor",
    checks: "Helpful health checks",
    audit: "Past Week Food Audit",
    strategy: "Eye and Brain Protection Tips",
    hobby: "How Your Hobby Helps",
    timetable: "1-Month Timetable",
    activeWeek: "Selected Week Detailed Meals",
    grocery: "Weekly Grocery List",
    noVoice: "No Tamil/Hindi voice found in this browser. For Tamil/Hindi speech, install the Windows Speech voice pack or open in Microsoft Edge.",
  },
  ta: {
    wellness: "ஆரோக்கிய மதிப்பெண்",
    strain: "திரை அழுத்த மதிப்பெண்",
    bmi: "உடல் நிறை குறியீட்டெண்",
    caloriesWater: "தினசரி கலோரி மற்றும் தண்ணீர் இலக்கு",
    doctorReport: "கட்டாய மருத்துவர் ஆலோசனை அறிக்கை",
    specialist: "யாரை அணுக வேண்டும்",
    reasons: "இந்த பரிந்துரைக்கான காரணங்கள்",
    questions: "மருத்துவரிடம் கேட்க வேண்டிய கேள்விகள்",
    checks: "பரிந்துரைக்கப்படும் பரிசோதனைகள்",
    audit: "கடந்த வார உணவு ஆய்வு",
    strategy: "கண் மற்றும் மூளை பாதுகாப்பு குறிப்புகள்",
    hobby: "உங்கள் பொழுதுபோக்கு எவ்வாறு உதவுகிறது",
    timetable: "ஒரு மாத கால அட்டவணை",
    activeWeek: "தேர்ந்தெடுக்கப்பட்ட வாரத்தின் தினசரி உணவு விவரம்",
    grocery: "வாராந்திர மளிகைப் பட்டியல்",
    noVoice: "இந்த உலாவியில் தமிழ் குரல் (Tamil TTS voice) இல்லை. தமிழ் குரலுக்கு Windows Speech அமைப்பில் Tamil voice நிறுவவும் அல்லது Microsoft Edge பயன்படுத்தவும்.",
  },
  hi: {
    wellness: "स्वास्थ्य स्कोर",
    strain: "स्क्रीन तनाव स्कोर",
    bmi: "बॉडी मास इंडेक्स",
    caloriesWater: "दैनिक कैलोरी और पानी का लक्ष्य",
    doctorReport: "अनिवार्य डॉक्टर परामर्श रिपोर्ट",
    specialist: "किससे परामर्श करें",
    reasons: "इस सिफारिश के कारण",
    questions: "डॉक्टर से पूछने के लिए प्रश्न",
    checks: "सुझाई गई स्वास्थ्य जांच",
    audit: "पिछले सप्ताह के भोजन की समीक्षा",
    strategy: "आंखों और मस्तिष्क की सुरक्षा के उपाय",
    hobby: "आपकी हॉबी कैसे मदद करती है",
    timetable: "एक महीने का टाइमटेबल",
    activeWeek: "चयनित सप्ताह का दैनिक भोजन विवरण",
    grocery: "साप्ताहिक किराना सूची",
    noVoice: "इस ब्राउज़र में हिंदी आवाज़ (Hindi TTS voice) उपलब्ध नहीं है। हिंदी आवाज़ के लिए Windows Speech सेटिंग्स में Hindi voice इंस्टॉल करें या Microsoft Edge का उपयोग करें।",
  },
  ml: {
    wellness: "ആരോഗ്യ സ്കോർ",
    strain: "സ്ക്രീൻ സ്ട്രെയിൻ സ്കോർ",
    bmi: "ബോഡി മാസ് ഇൻഡക്സ്",
    caloriesWater: "ദൈനംദിന കലോറിയും വെള്ളവും",
    doctorReport: "നിർബന്ധിത ഡോക്ടർ കൺസൾട്ടേഷൻ റിപ്പോർട്ട്",
    specialist: "ആരെ സമീപിക്കണം",
    reasons: "ഈ നിർദ്ദേശത്തിന്റെ കാരണങ്ങൾ",
    questions: "ഡോക്ടറോട് ചോദിക്കേണ്ട ചോദ്യങ്ങൾ",
    checks: "സഹായകരമായ ആരോഗ്യ പരിശോധനകൾ",
    audit: "കഴിഞ്ഞ ആഴ്ചയിലെ ഭക്ഷണ അവലോകനം",
    strategy: "കണ്ണിനും തലച്ചോറിനും സംരക്ഷണ ടിപ്പുകൾ",
    hobby: "നിങ്ങളുടെ ഹോബി എങ്ങനെ സഹായിക്കുന്നു",
    timetable: "1-മാസത്തെ ടൈംടേബിൾ",
    activeWeek: "തിരഞ്ഞെടുത്ത ആഴ്ചയിലെ ഭക്ഷണക്രമം",
    grocery: "ആഴ്ചയിലെ പലചരക്ക് പട്ടിക",
    noVoice: "ഈ ബ്രൗസറിൽ മലയാളം ശബ്ദം (Malayalam TTS voice) ലഭ്യമല്ല. Windows Speech സെറ്റിംഗ്സിൽ Malayalam voice ഇൻസ്റ്റാൾ ചെയ്യുക അല്ലെങ്കിൽ Microsoft Edge ഉപയോഗിക്കുക.",
  },
  te: {
    wellness: "వెల్నెస్ స్కోర్",
    strain: "స్క్రీన్ ఒత్తిడి స్కోర్",
    bmi: "బాడీ మాస్ ఇండెక్స్",
    caloriesWater: "రోజువారీ కేలరీలు మరియు నీటి లక్ష్యం",
    doctorReport: "తప్పనిసరి డాక్టర్ సంప్రదింపు నివేదిక",
    specialist: "ఎవరిని సంప్రదించాలి",
    reasons: "ఈ సిఫార్సు కారణాలు",
    questions: "డాక్టర్‌ను అడగవలసిన ప్రశ్నలు",
    checks: "ఉపయోగకరమైన ఆరోగ్య పరీక్షలు",
    audit: "గత వారం ఆహార సమీక్ష",
    strategy: "కంటి మరియు మెదడు రక్షణ చిట్కాలు",
    hobby: "మీ హాబీ ఎలా సహాయపడుతుంది",
    timetable: "1-నెల టైమ్‌టేబుల్",
    activeWeek: "ఎంచుకున్న వారం భోజన వివరాలు",
    grocery: "వారపు కిరాణా జాబితా",
    noVoice: "ఈ బ్రౌజర్‌లో తెలుగు వాయిస్ (Telugu TTS voice) అందుబాటులో లేదు. Windows Speech సెట్టింగ్స్‌లో Telugu voice ఇన్‌స్టాల్ చేయండి లేదా Microsoft Edge వాడండి.",
  },
  kn: {
    wellness: "ಆರೋಗ್ಯ ಸ್ಕೋರ್",
    strain: "ಸ್ಕ್ರೀನ್ ಒತ್ತಡ ಸ್ಕೋರ್",
    bmi: "ಬಾಡಿ ಮಾಸ್ ಇಂಡೆಕ್ಸ್",
    caloriesWater: "ದೈನಂದಿನ ಕ್ಯಾಲೋರಿ ಮತ್ತು ನೀರಿನ ಗುರಿ",
    doctorReport: "ಕಡ್ಡಾಯ ವೈದ್ಯರ ಸಮಾಲೋಚನೆ ವರದಿ",
    specialist: "ಯಾರನ್ನು ಸಂಪರ್ಕಿಸಬೇಕು",
    reasons: "ಈ ಶಿಫಾರಸಿನ ಕಾರಣಗಳು",
    questions: "ವೈದ್ಯರನ್ನು ಕೇಳಬೇಕಾದ ಪ್ರಶ್ನೆಗಳು",
    checks: "ಉಪಯುಕ್ತ ಆರೋಗ್ಯ ತಪಾಸಣೆಗಳು",
    audit: "ಕಳೆದ ವಾರದ ಆಹಾರ ವಿಮರ್ಶೆ",
    strategy: "ಕಣ್ಣು ಮತ್ತು ಮೆದುಳಿನ ರಕ್ಷಣಾ ಸಲಹೆಗಳು",
    hobby: "ನಿಮ್ಮ ಹವ್ಯಾಸ ಹೇಗೆ ಸಹಾಯ ಮಾಡುತ್ತದೆ",
    timetable: "1-ತಿಂಗಳ ವೇಳಾಪಟ್ಟಿ",
    activeWeek: "ಆಯ್ಕೆಮಾಡಿದ ವಾರದ ಆಹಾರ ವಿವರಗಳು",
    grocery: "ವಾರದ ದಿನಸಿ ಪಟ್ಟಿ",
    noVoice: "ಈ ಬ್ರೌಸರ್‌ನಲ್ಲಿ ಕನ್ನಡ ಧ್ವನಿ (Kannada TTS voice) ಲಭ್ಯವಿಲ್ಲ. Windows Speech ಸೆಟ್ಟಿಂಗ್‌ಗಳಲ್ಲಿ Kannada voice ಇನ್‌ಸ್ಟಾಲ್ ಮಾಡಿ ಅಥವಾ Microsoft Edge ಬಳಸಿ.",
  },
};

let speechCancelled = false;

function stopSpeech() {
  speechCancelled = true;
  if ("speechSynthesis" in window) {
    window.speechSynthesis.cancel();
  }
  state.speaking = false;
  const btn = $("listenReportBtn");
  if (btn) btn.textContent = t("listenBtn");
}

function splitSpeechChunks(text, maxLen = 190) {
  const cleaned = String(text || "").replace(/\s+/g, " ").trim();
  if (!cleaned) return [];
  const sentences = cleaned.split(/(?<=[.!?।;\n])\s+/);
  const chunks = [];
  let buf = "";

  for (const s of sentences) {
    if (s.length > maxLen) {
      if (buf) {
        chunks.push(buf);
        buf = "";
      }
      const parts = s.split(/(?<=,)\s+/);
      for (const p of parts) {
        if ((buf ? `${buf} ${p}` : p).length > maxLen && buf) {
          chunks.push(buf);
          buf = p;
        } else {
          buf = buf ? `${buf} ${p}` : p;
        }
      }
    } else if ((buf ? `${buf} ${s}` : s).length > maxLen && buf) {
      chunks.push(buf);
      buf = s;
    } else {
      buf = buf ? `${buf} ${s}` : s;
    }
  }
  if (buf) chunks.push(buf);
  return chunks;
}

function pickVoiceForLanguage(langCode) {
  if (!("speechSynthesis" in window)) return null;
  const voices = window.speechSynthesis.getVoices() || [];
  const bcpMap = { en: "en-IN", ta: "ta-IN", hi: "hi-IN", ml: "ml-IN", te: "te-IN", kn: "kn-IN" };
  const exact = (bcpMap[langCode] || "en-IN").toLowerCase();
  const prefix = langCode.toLowerCase();

  const exactMatches = voices.filter((v) => (v.lang || "").toLowerCase() === exact);
  const prefixMatches = voices.filter((v) => (v.lang || "").toLowerCase().startsWith(prefix));
  const pool = exactMatches.length ? exactMatches : prefixMatches;
  if (!pool.length) return null;

  return (
    pool.find((v) => /natural|online|google/i.test(v.name)) ||
    pool[0]
  );
}

function buildFullReportSpeechChunks(resp) {
  const lang = resp.output_language || "en";
  const lbl = SPEECH_LABELS[lang] || SPEECH_LABELS.en;
  const m = resp.metrics;
  const plan = resp.plan;
  const doc = plan.doctor_notes;

  const sections = [
    `${plan.plan_title}. ${plan.executive_summary}`,
    `${lbl.wellness}: ${m.wellness_score} / 100, ${m.activity_level_label}. ${lbl.strain}: ${m.neuro_strain_score} / 100, ${m.total_screen_hours} hrs. ${lbl.bmi}: ${m.bmi}, ${m.bmi_category}. ${lbl.caloriesWater}: ${m.target_calories_kcal} kcal, ${m.recommended_water_liters} L.`,
    `${lbl.doctorReport}. ${doc.category_title}. ${doc.urgency_level}. ${doc.summary} ${doc.doctor_help_guidance}`,
    `${lbl.specialist}: ${doc.recommended_specialist}.`,
    `${lbl.reasons}: ${(doc.why_this_category || []).join(". ")}.`,
    `${lbl.questions}: ${(doc.suggested_questions || []).join(". ")}.`,
    `${lbl.checks}: ${(doc.suggested_checks || []).join(". ")}.`,
    `${doc.disclaimer}`,
    `${lbl.audit}: ${(plan.past_week_audit || []).join(". ")}.`,
    `${lbl.strategy}: ${(plan.neuro_screen_strategy || []).join(". ")}.`,
    `${lbl.hobby}: ${plan.hobby_fitness_synergy}`,
  ];

  const weeks = plan.weeks || [];
  if (weeks.length) {
    const weekSummaries = weeks
      .map((w) => `${w.theme_title}. ${w.focus_summary}`)
      .join(". ");
    sections.push(`${lbl.timetable}: ${weekSummaries}.`);

    const activeWk = weeks[state.activeWeek] || weeks[0];
    if (activeWk && Array.isArray(activeWk.days)) {
      sections.push(`${lbl.activeWeek}: ${activeWk.theme_title}.`);
      for (const day of activeWk.days) {
        const mealText = (day.meals || [])
          .map((meal) => `${meal.slot_name}: ${meal.meal_items}`)
          .join(". ");
        sections.push(`${day.day_label}. ${mealText}. ${day.hobby_movement_task}. ${day.screen_detox_rule}.`);
      }
    }
  }

  if (Array.isArray(plan.grocery_list) && plan.grocery_list.length) {
    const groceryText = plan.grocery_list
      .map((g) => `${g.category}: ${(g.items || []).join(", ")}`)
      .join(". ");
    sections.push(`${lbl.grocery}: ${groceryText}.`);
  }

  return sections.flatMap((sec) => splitSpeechChunks(sec));
}

function setupAudioReader() {
  if ("speechSynthesis" in window) {
    window.speechSynthesis.getVoices();
    window.speechSynthesis.onvoiceschanged = () => window.speechSynthesis.getVoices();
  }

  $("listenReportBtn").addEventListener("click", () => {
    if (!("speechSynthesis" in window) || !state.lastResponse) return;
    if (state.speaking) {
      stopSpeech();
      return;
    }

    const outLang = state.lastResponse.output_language || "en";
    const langMap = { en: "en-IN", ta: "ta-IN", hi: "hi-IN", ml: "ml-IN", te: "te-IN", kn: "kn-IN" };
    const bcpLang = langMap[outLang] || "en-IN";
    const matchedVoice = pickVoiceForLanguage(outLang);

    if (outLang !== "en" && !matchedVoice) {
      const lbl = SPEECH_LABELS[outLang] || SPEECH_LABELS.en;
      $("fallbackHint").textContent = lbl.noVoice;
    }

    const chunks = buildFullReportSpeechChunks(state.lastResponse);
    if (!chunks.length) return;

    window.speechSynthesis.cancel();
    speechCancelled = false;
    state.speaking = true;
    $("listenReportBtn").textContent = t("stopListenBtn");

    let idx = 0;
    const speakNext = () => {
      if (speechCancelled || idx >= chunks.length) {
        state.speaking = false;
        $("listenReportBtn").textContent = t("listenBtn");
        return;
      }
      const utter = new SpeechSynthesisUtterance(chunks[idx]);
      utter.lang = bcpLang;
      if (matchedVoice) utter.voice = matchedVoice;
      utter.onend = () => {
        idx += 1;
        speakNext();
      };
      utter.onerror = () => {
        idx += 1;
        speakNext();
      };
      window.speechSynthesis.speak(utter);
    };

    speakNext();
  });
}

// Canvas 2D PNG Exporters
function wrapCanvasText(ctx, text, maxWidth) {
  const words = String(text || "").split(/\s+/);
  const lines = [];
  let line = "";
  for (const word of words) {
    const test = line ? `${line} ${word}` : word;
    if (ctx.measureText(test).width > maxWidth && line) {
      lines.push(line);
      line = word;
    } else {
      line = test;
    }
  }
  if (line) lines.push(line);
  return lines.length ? lines : [""];
}

function downloadTimetablePng() {
  if (!state.lastResponse) return;
  const week = state.lastResponse.plan.weeks[state.activeWeek] || state.lastResponse.plan.weeks[0];
  const doc = state.lastResponse.plan.doctor_notes;
  const days = week.days || [];
  if (!days.length) return;

  const width = 1500;
  const colWidths = [130, 220, 270, 290, 230, 280];
  const startX = 40;
  const canvas = document.createElement("canvas");
  const ctx = canvas.getContext("2d");
  ctx.font = '14px "Noto Sans", "Noto Sans Tamil", "Noto Sans Devanagari", sans-serif';

  const rowLayouts = days.map((day) => {
    const cellLines = (day.meals || []).slice(0, 5).map((m, idx) =>
      wrapCanvasText(ctx, m.meal_items, colWidths[idx + 1] - 18)
    );
    const maxLines = Math.max(2, ...cellLines.map((l) => l.length));
    return {
      dayName: day.day_label,
      cellLines,
      rowHeight: 22 + maxLines * 19,
    };
  });

  const totalTableH = 44 + rowLayouts.reduce((acc, r) => acc + r.rowHeight, 0);
  const height = 270 + totalTableH + 60;
  canvas.width = width;
  canvas.height = height;

  ctx.fillStyle = "#f8fafc";
  ctx.fillRect(0, 0, width, height);

  const grad = ctx.createLinearGradient(0, 0, width, 110);
  grad.addColorStop(0, "#0284c7");
  grad.addColorStop(1, "#059669");
  ctx.fillStyle = grad;
  ctx.fillRect(0, 0, width, 112);

  ctx.fillStyle = "#ffffff";
  ctx.font = 'bold 26px "Noto Sans", "Noto Sans Tamil", "Noto Sans Devanagari", sans-serif';
  ctx.fillText(state.lastResponse.plan.plan_title, startX, 42);
  ctx.font = '17px "Noto Sans", "Noto Sans Tamil", "Noto Sans Devanagari", sans-serif';
  ctx.fillText(week.theme_title, startX, 72);
  ctx.fillText(
    `Targets: ${week.daily_calorie_target} kcal/day | ${week.daily_water_target_liters} L Water | ${week.daily_steps_target} Steps | Screen <= ${week.max_recreational_screen_hours}h`,
    startX,
    98
  );

  const badgeColors = { green: "#059669", amber: "#d97706", red: "#dc2626" };
  ctx.fillStyle = "#ffffff";
  ctx.strokeStyle = badgeColors[doc.badge_color] || "#0284c7";
  ctx.lineWidth = 3;
  ctx.fillRect(startX, 128, width - 80, 62);
  ctx.strokeRect(startX, 128, width - 80, 62);

  ctx.fillStyle = badgeColors[doc.badge_color] || "#0284c7";
  ctx.font = 'bold 18px "Noto Sans", "Noto Sans Tamil", "Noto Sans Devanagari", sans-serif';
  ctx.fillText(doc.category_title, startX + 16, 155);
  ctx.fillStyle = "#475569";
  ctx.font = '14px "Noto Sans", "Noto Sans Tamil", "Noto Sans Devanagari", sans-serif';
  ctx.fillText(doc.urgency_level, startX + 16, 178);

  let y = 208;
  const headers = ["Day", ...(days[0].meals || []).slice(0, 5).map((m) => `${m.slot_name} (${m.time_window})`)];
  ctx.fillStyle = "#e0f2fe";
  ctx.fillRect(startX, y, width - 80, 44);
  ctx.strokeStyle = "#cbd5e1";
  ctx.lineWidth = 1;
  ctx.strokeRect(startX, y, width - 80, 44);

  let cx = startX;
  headers.forEach((h, idx) => {
    ctx.fillStyle = "#0284c7";
    ctx.font = 'bold 14px "Noto Sans", "Noto Sans Tamil", "Noto Sans Devanagari", sans-serif';
    ctx.fillText(h.slice(0, 28), cx + 8, y + 27);
    cx += colWidths[idx];
  });
  y += 44;

  rowLayouts.forEach((row, rIdx) => {
    ctx.fillStyle = rIdx % 2 === 0 ? "#ffffff" : "#f1f5f9";
    ctx.fillRect(startX, y, width - 80, row.rowHeight);
    ctx.strokeStyle = "#cbd5e1";
    ctx.strokeRect(startX, y, width - 80, row.rowHeight);

    let x = startX;
    ctx.fillStyle = "#0284c7";
    ctx.font = 'bold 15px "Noto Sans", "Noto Sans Tamil", "Noto Sans Devanagari", sans-serif';
    ctx.fillText(row.dayName, x + 10, y + 26);
    x += colWidths[0];

    row.cellLines.forEach((lines, cIdx) => {
      ctx.beginPath();
      ctx.moveTo(x, y);
      ctx.lineTo(x, y + row.rowHeight);
      ctx.stroke();

      ctx.fillStyle = "#0f172a";
      ctx.font = '14px "Noto Sans", "Noto Sans Tamil", "Noto Sans Devanagari", sans-serif';
      lines.forEach((ln, lIdx) => {
        ctx.fillText(ln, x + 9, y + 24 + lIdx * 19);
      });
      x += colWidths[cIdx + 1];
    });

    y += row.rowHeight;
  });

  ctx.fillStyle = "#64748b";
  ctx.font = '13px "Noto Sans", "Noto Sans Tamil", "Noto Sans Devanagari", sans-serif';
  ctx.fillText(doc.disclaimer, startX, height - 22);

  triggerPngDownload(canvas, `neuro-diet-week${week.week_number}-timetable-${state.outputLang}.png`);
}

function downloadDoctorPng() {
  if (!state.lastResponse) return;
  const doc = state.lastResponse.plan.doctor_notes;
  const m = state.lastResponse.metrics;
  const width = 1100;
  const canvas = document.createElement("canvas");
  const ctx = canvas.getContext("2d");
  ctx.font = '17px "Noto Sans", "Noto Sans Tamil", "Noto Sans Devanagari", sans-serif';

  const sections = [
    { title: "Summary", lines: wrapCanvasText(ctx, doc.summary, width - 110) },
    { title: "Guidance", lines: wrapCanvasText(ctx, doc.doctor_help_guidance, width - 110) },
    { title: "Reasons", lines: doc.why_this_category.flatMap((r) => wrapCanvasText(ctx, `• ${r}`, width - 110)) },
    { title: "Questions for Doctor", lines: doc.suggested_questions.flatMap((q) => wrapCanvasText(ctx, `• ${q}`, width - 110)) },
    { title: "Suggested Checks", lines: doc.suggested_checks.flatMap((c) => wrapCanvasText(ctx, `• ${c}`, width - 110)) },
  ];

  let height = 230;
  sections.forEach((s) => {
    height += 48 + s.lines.length * 24;
  });

  canvas.width = width;
  canvas.height = height;

  ctx.fillStyle = "#f8fafc";
  ctx.fillRect(0, 0, width, height);

  const badgeColors = { green: "#059669", amber: "#d97706", red: "#dc2626" };
  const accent = badgeColors[doc.badge_color] || "#0284c7";

  ctx.fillStyle = accent;
  ctx.fillRect(0, 0, width, 16);

  ctx.fillStyle = "#0f172a";
  ctx.font = 'bold 26px "Noto Sans", "Noto Sans Tamil", "Noto Sans Devanagari", sans-serif';
  ctx.fillText(doc.category_title, 40, 62);

  ctx.fillStyle = "#475569";
  ctx.font = '17px "Noto Sans", "Noto Sans Tamil", "Noto Sans Devanagari", sans-serif';
  ctx.fillText(
    `${state.lastResponse.profile_alias} | BMI: ${m.bmi} (${m.bmi_category}) | Screen: ${m.total_screen_hours}h | Wellness: ${m.wellness_score}/100`,
    40,
    96
  );
  ctx.fillStyle = accent;
  ctx.fillText(`${doc.urgency_level} | ${doc.recommended_specialist}`, 40, 126);

  let y = 166;
  sections.forEach((sec) => {
    const boxH = 38 + sec.lines.length * 24;
    ctx.fillStyle = "#ffffff";
    ctx.strokeStyle = "#e2e8f0";
    ctx.lineWidth = 1.5;
    ctx.fillRect(40, y, width - 80, boxH);
    ctx.strokeRect(40, y, width - 80, boxH);
    ctx.fillStyle = "#0284c7";
    ctx.font = 'bold 18px "Noto Sans", "Noto Sans Tamil", "Noto Sans Devanagari", sans-serif';
    ctx.fillText(sec.title, 56, y + 26);

    ctx.fillStyle = "#0f172a";
    ctx.font = '16px "Noto Sans", "Noto Sans Tamil", "Noto Sans Devanagari", sans-serif';
    let ly = y + 52;
    sec.lines.forEach((ln) => {
      ctx.fillText(ln, 56, ly);
      ly += 24;
    });
    y += boxH + 14;
  });

  ctx.fillStyle = "#64748b";
  ctx.font = '14px "Noto Sans", "Noto Sans Tamil", "Noto Sans Devanagari", sans-serif';
  ctx.fillText(doc.disclaimer, 40, height - 22);

  triggerPngDownload(canvas, `neuro-diet-doctor-report-${state.outputLang}.png`);
}

function triggerPngDownload(canvas, filename) {
  const link = document.createElement("a");
  link.download = filename;
  link.href = canvas.toDataURL("image/png");
  link.click();
}

function setupVoiceInput() {
  const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
  $("voiceBtn").addEventListener("click", () => {
    if (!SpeechRec) {
      alert(t("voiceUnsupported"));
      return;
    }
    const recognition = new SpeechRec();
    const langMap = { en: "en-IN", ta: "ta-IN", hi: "hi-IN", ml: "ml-IN", te: "te-IN", kn: "kn-IN" };
    recognition.lang = langMap[state.uiLang] || "en-IN";
    recognition.interimResults = false;
    recognition.maxAlternatives = 1;

    $("voiceBtnText").textContent = t("voiceListening");
    recognition.onresult = (event) => {
      const spoken = event.results[0][0].transcript;
      const box = $("weeklyFoodHabits");
      box.value = box.value.trim() ? `${box.value.trim()} ${spoken}` : spoken;
      updateCockpit();
    };
    recognition.onend = () => {
      $("voiceBtnText").textContent = t("voiceBtn");
    };
    recognition.onerror = () => {
      $("voiceBtnText").textContent = t("voiceBtn");
    };
    recognition.start();
  });
}

function init() {
  document.body.classList.remove("dark-theme");
  localStorage.removeItem("neuro_diet_theme_v1");
  localStorage.removeItem("neuro_diet_theme_v2");

  // Main 2-tab switch (Home <-> Planner)
  $("navHomeBtn").addEventListener("click", () => switchMainTab("home"));
  $("navPlannerBtn").addEventListener("click", () => switchMainTab("planner"));
  $("heroStartBtn").addEventListener("click", () => switchMainTab("planner"));
  $("bottomStartBtn").addEventListener("click", () => switchMainTab("planner"));

  // Language controls
  $("uiLanguage").addEventListener("change", (e) => {
    state.uiLang = e.target.value;
    if (state.syncLang) {
      state.outputLang = state.uiLang;
      $("outputLanguage").value = state.uiLang;
    }
    applyTranslations();
  });

  $("outputLanguage").addEventListener("change", (e) => {
    state.outputLang = e.target.value;
    if (state.outputLang !== state.uiLang) {
      state.syncLang = false;
      $("syncLanguages").checked = false;
    }
  });

  $("syncLanguages").addEventListener("change", (e) => {
    state.syncLang = e.target.checked;
    if (state.syncLang) {
      state.outputLang = state.uiLang;
      $("outputLanguage").value = state.uiLang;
    }
  });

  // Wizard navigation with strict validation
  $("toStep2Btn").addEventListener("click", () => {
    if (validateStep(1)) goToStep(2);
  });
  $("backTo1Btn").addEventListener("click", () => goToStep(1));
  $("toStep3Btn").addEventListener("click", () => {
    if (validateStep(2)) goToStep(3);
  });
  $("backTo2Btn").addEventListener("click", () => goToStep(2));
  $("editInputsBtn").addEventListener("click", showWizardView);

  document.querySelectorAll(".step-pill").forEach((pill) => {
    pill.addEventListener("click", () => {
      const target = Number(pill.getAttribute("data-goto-step"));
      if (target < state.wizardStep) {
        goToStep(target);
      } else if (target === 2 && validateStep(1)) {
        goToStep(2);
      } else if (target === 3 && validateStep(1) && validateStep(2)) {
        goToStep(3);
      }
    });
  });

  // Choice cards (Diet & Goal)
  ["dietChoices", "goalChoices"].forEach((groupId) => {
    const hiddenId = groupId === "dietChoices" ? "dietPreference" : "goal";
    $(groupId)
      .querySelectorAll(".choice-card")
      .forEach((btn) => {
        btn.addEventListener("click", () => {
          setChoiceGroup(groupId, hiddenId, btn.getAttribute("data-val"));
        });
      });
  });

  // Attractive - / + number stepper buttons
  document.querySelectorAll(".step-adj-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      const targetId = btn.getAttribute("data-step-target");
      const delta = Number(btn.getAttribute("data-step-delta"));
      const inp = $(targetId);
      if (!inp) return;
      const minVal = inp.min !== "" ? Number(inp.min) : 0;
      const maxVal = inp.max !== "" ? Number(inp.max) : 999999;
      const current = inp.value.trim() === "" ? (delta > 0 ? minVal : minVal) : Number(inp.value);
      const next = Math.max(minVal, Math.min(maxVal, Number((current + delta).toFixed(2))));
      inp.value = String(next);
      updateCockpit();
    });
  });

  // Multi-select Hobby chips
  $("hobbyChips")
    .querySelectorAll("button")
    .forEach((btn) => {
      btn.addEventListener("click", () => {
        const hobbyName = btn.getAttribute("data-hobby");
        btn.classList.toggle("selected");
        const existing = $("hobby")
          .value.split(",")
          .map((s) => s.trim())
          .filter(Boolean);
        const presetNames = Array.from($("hobbyChips").querySelectorAll("button")).map((b) =>
          b.getAttribute("data-hobby")
        );
        const customOnly = existing.filter((h) => !presetNames.includes(h));
        const selectedPresets = Array.from($("hobbyChips").querySelectorAll("button.selected")).map((b) =>
          b.getAttribute("data-hobby")
        );
        $("hobby").value = [...selectedPresets, ...customOnly].join(", ");
      });
    });

  // Quick-tap Food chips
  $("foodQuickChips")
    .querySelectorAll("button")
    .forEach((btn) => {
      btn.addEventListener("click", () => {
        const snippet = btn.getAttribute("data-food");
        const box = $("weeklyFoodHabits");
        const current = box.value.trim();
        if (!current.toLowerCase().includes(snippet.toLowerCase())) {
          box.value = current ? `${current}; ${snippet}` : snippet;
        }
        btn.classList.add("selected");
        updateCockpit();
      });
    });

  // Live Cockpit listeners
  [
    "weightKg",
    "heightCm",
    "stepsPerDay",
    "phoneHours",
    "laptopHours",
    "tvHours",
    "tabletHours",
    "weeklyFoodHabits",
  ].forEach((id) => $(id).addEventListener("input", updateCockpit));

  // Dashboard tabs
  document.querySelectorAll(".tabs-bar .tab-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".tabs-bar .tab-btn").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      const targetId = btn.getAttribute("data-tab");
      document.querySelectorAll(".tab-panel").forEach((p) => p.classList.add("hidden"));
      $(targetId).classList.remove("hidden");
    });
  });

  // Form submit
  $("healthForm").addEventListener("submit", (e) => {
    e.preventDefault();
    if (!validateStep(1)) {
      goToStep(1);
      validateStep(1);
      return;
    }
    if (!validateStep(2)) {
      goToStep(2);
      validateStep(2);
      return;
    }
    if (!validateStep(3)) return;
    runAnalysis(collectFormPayload());
  });

  // Exports & Simulator
  $("downloadTimetablePng").addEventListener("click", downloadTimetablePng);
  $("downloadDoctorPng").addEventListener("click", downloadDoctorPng);
  $("downloadPdfBtn").addEventListener("click", () => window.print());

  ["simPhone", "simLaptop", "simSteps", "simWater"].forEach((id) => {
    $(id).addEventListener("input", updateSimulator);
  });

  localStorage.removeItem("neuro_diet_history_v1");
  localStorage.removeItem("neuro_diet_tracker_v1");
  setupVoiceInput();
  setupAudioReader();
  applyTranslations();
  switchMainTab("home");

  if ("serviceWorker" in navigator) {
    const isLocal = ["localhost", "127.0.0.1"].includes(window.location.hostname);
    if (isLocal) {
      navigator.serviceWorker.getRegistrations().then((regs) => regs.forEach((r) => r.unregister())).catch(() => null);
    } else {
      navigator.serviceWorker.register("/sw.js").catch(() => null);
    }
  }
}

init();
