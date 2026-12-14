# Neuro Diet - Health

Zero-cost, multilingual (**English, Tamil `தமிழ்`, Hindi `हिन्दी`, Malayalam `മലയാളം`, Telugu `తెలుగు`, Kannada `ಕನ್ನಡ`**) AI 1-month diet planner, digital screen-habit analyzer, and mandatory doctor-consultation triage web app (PWA).

## Key Features
- **Full Health & Screen-Habit Intake**: Age, gender, weight, height, hobby, water intake, steps walked, sleep, diet preference, medical conditions, **Phone / Laptop / TV / Tablet** daily hours, and **last 1 week food habits**.
- **6-Language Input & Independent Output**:
  - Switch the UI/Input language (`English`, `தமிழ்`, `हिन्दी`, `മലയാളം`, `తెలుగు`, `ಕನ್ನಡ`) and optionally choose a **different Report Output Language** (e.g., enter habits in English and export the diet timetable & doctor report in Tamil, Hindi, Malayalam, Telugu, or Kannada).
  - Built-in **Web Speech Voice Input & Full-Report Audio Read-Aloud** (`en-IN`, `ta-IN`, `hi-IN`, `ml-IN`, `te-IN`, `kn-IN`).
- **Free-Tier Gemini AI + Smart Offline Fallback**:
  - Uses Google AI Studio free-tier models (`gemini-4-hydrogen`, `gemini-3.8-flash`, `gemini-3.6-flash`, `gemini-3.5-flash-lite`) with strict JSON schema output.
  - Automatically falls back to a multilingual deterministic engine if no API key is set or rate limits occur.
- **Mandatory Doctor Consultation Report (Every Run)**:
  - Hybrid deterministic + AI triage assigns **Not Needed (Green)**, **Optional Guidance (Amber)**, or **Doctor Consultation Needed (Red)**.
  - When high-risk/unhealthy markers exist, AI switches to `SAFE_BASELINE_ONLY` and avoids prescribing strict diets without doctor approval.
- **Timetable, Charts, What-If Simulator & Exports**:
  - 4-week structured timetable + weekly smart grocery list + daily check-in streak tracker.
  - Interactive **What-If Lifestyle Simulator** (zero extra API calls).
  - One-click **PNG Downloads** (Timetable PNG + Doctor Report PNG) and **Full Printable PDF Report** (`Ctrl+P` / Save as PDF with full Tamil/Hindi Unicode support).

## Run Locally (Laptop + Phone on Same Wi-Fi)

1. Optional: copy `.env.example` to `.env` and add your free Google AI Studio key:
   ```powershell
   copy .env.example .env
   ```
2. Start the app:
   ```powershell
   python run.py
   ```
3. Open on laptop: `http://127.0.0.1:8000`
4. Open on phone (same Wi-Fi): use the **Mobile URL** printed in the terminal (e.g., `http://192.168.x.x:8000`), and tap **"Add to Home Screen"** to install as a PWA.

## Run Tests

```powershell
pytest -v
```

## Free Cloud Hosting (₹0 / $0)
- **Render (Free Tier)**: Push this repo to GitHub, select **New Blueprint** in Render (uses `render.yaml`), and set `GEMINI_API_KEY` in Environment Variables.
- **Hugging Face Spaces (Docker)**: Create a Docker Space and push this repo (uses `Dockerfile`).
