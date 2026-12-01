# Trip75 — AI Student Travel Assistant

A **pure-Python** Streamlit web application built to help college student groups plan trips without risking their **75% attendance cutoff**. Trip75 aligns squads across academic leave limits, budgets, dietary preferences, travel distances from multiple campus cities, hotel recommendations, expense splitting, and voting.

---

## Key Features

- **75% Attendance Shield (`attendance.py`)**: Calculates exact safe leave days, projected attendance after a trip, debar risk alerts, and consecutive classes needed to recover.
- **Squad Coordination & Compatibility (`compatibility.py`, `database.py`)**: Create groups, invite friends by username, and score group harmony (0–100) across budget spread, food overlap, accommodation style, interests, dates, and attendance safety.
- **Distance-Aware Destination Discovery (`distance.py`, `recommendation.py`, `data/destinations.csv`)**:
  - Ranks **50 curated Indian destinations** against squad interests, daily budget cap, season, safety, and real travel distance (`km`) from every member's starting city.
  - Includes precomputed major-city distances (`Delhi`, `Mumbai`, `Bangalore`, `Hyderabad`, `Chennai`, `Kolkata`, `Pune`), nearest railhead/airport (`nearest_hub`), and Haversine estimates for 30+ college hubs.
  - Works in **both Google AI mode and Offline Python mode** with travel time and round-trip fare estimates across `Train`, `Bus`, `Flight`, and `Roadtrip / Car`.
- **Google AI Trip Planner Agent (`ai.py`, `itinerary.py`)**:
  - Plans an end-to-end realistic trip tailored to the group's starting cities, budgets, food rules, stay preference (`hostel`, `dorm`, `hotel`, `resort`, `homestay`), chosen transport mode, and custom group notes.
  - Outputs executive summary, multi-city transit logistics, **3 recommended hotels/hostels**, realistic day-by-day slots (respecting Day 1 arrival and Final Day departure transit), cost breakdown, and packing checklist.
  - Powered by Google Gemini (`gemini-2.5-flash` / `2.0-flash` / `1.5-flash`) with automatic offline Python fallbacks when no API key is present or AI mode is toggled off.
- **Budget Planner & Expense Splitter (`budget.py`, `expense.py`)**: Interactive per-category cost estimator with donut chart, equal/percent/custom bill splits, direct repayment tracking, and minimal debt settlement transfers.
- **Squad Voting & Safety (`vote.py`, `weather.py`, `safety.py`)**: One-member-one-vote destination polling, simulated destination weather + activity ideas, and national emergency helplines.

---

## Quick Demo

- **Web UI Demo**: Launch the app and click **🚀 Launch Live Demo Squad** on the login screen to enter a pre-seeded 4-student multi-city squad (`Sem-Break Goa Squad (Demo)`) with sample expenses, settlements, and votes.
- **CLI Demo**: Run the terminal walkthrough:
  ```bash
  python3 demo.py
  ```

---

## Local Setup

1. **Create and activate a virtual environment & install dependencies**:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
2. **Configure Google Gemini AI (optional — app works offline without it)**:
   - Get a free key from [Google AI Studio](https://aistudio.google.com/apikey).
   - Add it to `.env` in the project root (already ignored by `.gitignore`):
     ```env
     GEMINI_API_KEY=your_key_here
     ```
3. **Run the app**:
   ```bash
   streamlit run main.py
   ```

---

## Deploying to Streamlit Community Cloud

1. Push this repository to GitHub (`.env`, `.streamlit/secrets.toml`, `users.db`, and `.venv/` are excluded via `.gitignore`).
2. Sign in at [share.streamlit.io](https://share.streamlit.io) and click **Create app**.
3. Select your repository, branch `main`, and set **Main file path** to `main.py`.
4. Open **Advanced settings → Secrets** and add:
   ```toml
   GEMINI_API_KEY = "your_key_here"
   ```
5. Click **Deploy**.

---

## Project Structure

| File / Folder | Purpose |
| :--- | :--- |
| `main.py` | Application entrypoint for Streamlit |
| `app.py` | Full dark dashboard UI, top navigation, and page views |
| `database.py` | SQLite persistence (`users.db`) for users, profiles, squads, expenses, payments, and votes |
| `distance.py` | City coordinates, Haversine distance math, and transport mode/fare estimation |
| `recommendation.py` | Multi-factor destination ranking engine |
| `ai.py` | Google Gemini AI Agent + deterministic offline Python fallbacks |
| `itinerary.py` | Offline day-wise itinerary builder and stay recommendations |
| `attendance.py` | 75% attendance feasibility, safe leave days, and recovery math |
| `budget.py` | Trip cost breakdown and split math |
| `compatibility.py` | Squad harmony scoring across preferences and attendance |
| `expense.py` | Balance calculation and minimal settlement transfer solver |
| `weather.py` / `safety.py` / `vote.py` | Simulated weather tips, emergency contacts, and squad voting |
| `demo.py` | One-click demo squad seeder (`seed_demo`) and CLI demo |
| `utils.py` | Password hashing, validation, date, and currency formatting helpers |
| `data/destinations.csv` | 50 Indian destinations with `nearest_hub` and major-city distances (km) |
| `.streamlit/config.toml` | Locked dark theme and server configuration |

---

## Notes

- Passwords are SHA-256 salted hashes (demo-grade; use `bcrypt` or `argon2` for production).
- Weather conditions are simulated sample data, not live forecasts.
- Data is stored locally in `users.db` (ephemeral on free cloud hosts across container restarts).
