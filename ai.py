"""Google Gemini AI Agent + deterministic offline fallbacks (pure Python)."""
import os
import json
import re
from pathlib import Path
from dotenv import load_dotenv
import distance
import itinerary

load_dotenv(Path(__file__).parent / ".env", override=False)  # reads .env automatically

def _get_key(api_key: str = "") -> str:
    """Resolve GEMINI_API_KEY from arg, .env/env, or Streamlit Cloud secrets."""
    key = (api_key or os.getenv("GEMINI_API_KEY", "")).strip()
    if key:
        return key
    try:
        import streamlit as st
        return str(st.secrets.get("GEMINI_API_KEY", "")).strip()
    except Exception:
        return ""

def has_api_key(api_key: str = "") -> bool:
    return bool(_get_key(api_key))

MODELS = ("gemini-3.1-flash-lite-preview", "gemini-3-flash-preview", "gemini-flash-latest")

def _generate(prompt: str, api_key: str = "", json_mode: bool = False) -> str:
    """Try active Gemini Flash models in order; return text or '' on failure."""
    key = _get_key(api_key)
    if not key:
        return ""
    try:
        import google.generativeai as genai
        genai.configure(api_key=key)
        cfg = {"response_mime_type": "application/json"} if json_mode else None
        for model_name in MODELS:
            try:
                model = genai.GenerativeModel(model_name, generation_config=cfg)
                resp = model.generate_content(prompt, request_options={"timeout": 20})
                text = (resp.text or "").strip()
                if text:
                    return text
            except Exception:
                continue
        return ""
    except Exception:
        return ""

def ask(prompt: str, fallback: str, use_ai: bool = True, api_key: str = "") -> str:
    """Send prompt to Gemini when enabled, otherwise return deterministic fallback."""
    if not use_ai:
        return fallback
    text = _generate(prompt, api_key=api_key, json_mode=False)
    return text if text else fallback

# ---- Feature-specific helpers (With AI + Without AI) ----

def explain_attendance(result: dict, use_ai: bool = True, api_key: str = "") -> str:
    fb = (f"You are at {result['current']}%. Taking leave would project you to "
          f"{result['projected']}%. You can safely take {result['safe_leave_days']} "
          f"leave days. " + ("You are attendance-eligible!" if result["eligible"]
                             else f"You will need {result['recovery_classes']} extra classes to recover."))
    return ask(f"Explain simply for a college student: current attendance "
               f"{result['current']}%, projected {result['projected']}%, "
               f"safe leave days {result['safe_leave_days']}, "
               f"eligible {result['eligible']}. Keep it concise, friendly, under 70 words.",
               fb, use_ai=use_ai, api_key=api_key)

def explain_recommendation(top: list, origins: list | None = None,
                           use_ai: bool = True, api_key: str = "") -> str:
    names = ", ".join(t.get("name", "") for t in top[:3])
    origin_txt = ", ".join(origins) if origins else "your campus"
    dist_bits = ", ".join(
        f"{t['name']} ({t['row'].get('distance_km') or '?'} km, ~{t['row'].get('est_travel_hours')}h by {t['row'].get('recommended_mode')})"
        for t in top[:3]
    )
    fb = (f"Top picks from {origin_txt}: {dist_bits}. "
          f"These balance your group's daily budget, travel distance, and interests.")
    return ask(f"A college squad starting from {origin_txt} has top 3 destinations: {dist_bits}. "
               f"Briefly explain why these fit their budget, distance, and college group vibe in 80 words.",
               fb, use_ai=use_ai, api_key=api_key)

def explain_distance(transit: dict, dest_name: str, budget_per_day: float = 2000,
                     use_ai: bool = True, api_key: str = "") -> str:
    """Distance & transit comparison in both Without-AI and With-AI modes."""
    cities = transit.get("per_city", [])
    city_lines = [
        f"{c['city']}: {c['km'] or '?'} km (~{c['hours']}h by {c['mode']}, ~₹{c['round_trip_cost']} round-trip)"
        for c in cities
    ]
    summary_line = " | ".join(city_lines)

    # Compare all 4 modes offline for the primary city
    primary = cities[0] if cities else {"city": "Campus", "km": 500}
    km = primary.get("km")
    comparisons = []
    for m in ("Bus", "Train", "Roadtrip / Car", "Flight"):
        est = distance.estimate_transit(km, m, budget_per_day, dest_name=dest_name)
        comparisons.append(f"{m}: {est['hours']}h (~₹{est['round_trip_cost']})")

    fb = (f"Distance breakdown to {dest_name}: {summary_line}. "
          f"Mode comparison from {primary['city']}: " + " · ".join(comparisons) +
          f". Recommended student option: {transit.get('recommended_mode', 'Train')}.")

    if not use_ai:
        return fb

    prompt = (
        f"You are a student travel transit advisor in India. A college group is going to {dest_name}. "
        f"Computed distances: {summary_line}. Daily budget is ₹{int(budget_per_day)}/person. "
        f"Give practical, realistic route & mode advice (best overnight train/bus/flight strategy, "
        f"closest major station/airport, and how multi-city friends can sync arrival) in under 90 words."
    )
    return ask(prompt, fb, use_ai=True, api_key=api_key)

def resolve_conflict(a: dict, b: dict, use_ai: bool = True, api_key: str = "") -> str:
    a_name = a.get("name", "Option A")
    b_name = b.get("name", "Option B")
    a_bpd = a.get("row", {}).get("budget_per_day", 1500)
    b_bpd = b.get("row", {}).get("budget_per_day", 1500)
    fb = (f"Trade-off: {a_name} scores {a.get('score')} vs {b_name} at {b.get('score')}. "
          f"If budget is tighter, {a_name if a_bpd < b_bpd else b_name} saves money. "
          f"Compromise idea: do a 3-day weekend to the pricier spot or put it to a direct group vote.")
    return ask(f"Two students argue: {a_name} (score {a.get('score')}, ₹{a_bpd}/day) "
               f"vs {b_name} (score {b.get('score')}, ₹{b_bpd}/day). "
               f"Explain the trade-off and suggest one compromise in 60 words.",
               fb, use_ai=use_ai, api_key=api_key)

def packing_list(dest: dict, use_ai: bool = True, api_key: str = "") -> str:
    fb = "Essentials to pack: College & Govt ID, chargers & power bank, comfortable walking shoes, light jacket, rain poncho, basic first aid, and emergency cash."
    return ask(f"Make a short packing list for a student trip to {dest.get('name', 'destination')} "
               f"({dest.get('weather', 'pleasant')}, best season {dest.get('best_season', 'all-year')}). Bullet points only.",
               fb, use_ai=use_ai, api_key=api_key)

def itinerary_enhance(plan: dict, dest: dict, use_ai: bool = True, api_key: str = "") -> str:
    fb = "Pro-tip: Include a student-budget street food crawl in the evening, and keep one indoor museum or cafe handy in case of rain or transit delays."
    return ask(f"Here is a day-wise plan for {dest.get('name', 'destination')}: {plan.get('days', [])}. "
               f"Add one local food spot and one backup indoor activity per day. Keep it brief.",
               fb, use_ai=use_ai, api_key=api_key)

# ---- Google AI Full Trip Planner Agent ----

def _extract_json(text: str) -> dict | None:
    """Safely parse JSON even if wrapped in markdown fences."""
    cleaned = text.strip()
    m = re.search(r"```(?:json)?\s*(\{.*\})\s*```", cleaned, re.DOTALL)
    if m:
        cleaned = m.group(1)
    try:
        return json.loads(cleaned)
    except Exception:
        return None

def plan_full_trip(members: list, dest: dict, days: int,
                   transport_mode: str = "Auto", stay_pref: str = "hostel",
                   user_notes: str = "", use_ai: bool = True, api_key: str = "") -> dict:
    """
    Google AI Trip Planner Agent (with full offline Python fallback).
    Builds a realistic end-to-end trip plan using the group's starting cities,
    budgets, food/stay preferences, chosen transport mode, and custom notes.
    """
    # Normalize members into profile dicts with names
    profiles = []
    for m in members:
        if isinstance(m, (list, tuple)) and len(m) >= 3:
            p = dict(m[2] or {})
            p["username"] = m[1]
            profiles.append(p)
        elif isinstance(m, dict):
            profiles.append(m)

    if not profiles:
        profiles = [{"username": "Student", "starting_city": "Bangalore", "budget": 2000,
                     "food": "any", "accommodation": stay_pref, "interests": "beach,nature"}]

    origins = [p.get("starting_city") or "Bangalore" for p in profiles]
    foods = sorted({str(p.get("food") or "any").lower() for p in profiles})
    avg_budget = round(sum(float(p.get("budget") or 2000) for p in profiles) / len(profiles))
    min_budget = round(min(float(p.get("budget") or 2000) for p in profiles))
    food_pref = "veg" if "veg" in foods and "non-veg" not in foods else "any"

    # Grounded offline base plan (handles exact Haversine distance, transit hours/fare, fallback stays)
    base = itinerary.build(
        dest=dest,
        days=days,
        people=len(profiles),
        starting_cities=origins,
        transport_mode=transport_mode,
        stay_pref=stay_pref,
        food_pref=food_pref,
    )
    base["transit_advice"] = explain_distance(
        base["transit_plan"], dest.get("name", ""), avg_budget, use_ai=False
    )

    if not use_ai:
        return base

    if not _get_key(api_key):
        base["mode_used"] = "Offline Python Planner (Add GEMINI_API_KEY for Google AI Agent)"
        return base

    member_brief = [
        {
            "name": p.get("name") or p.get("username"),
            "starting_city": p.get("starting_city") or "Bangalore",
            "daily_budget_inr": p.get("budget") or 2000,
            "food": p.get("food") or "any",
            "stay": p.get("accommodation") or stay_pref,
            "interests": p.get("interests") or "",
        }
        for p in profiles
    ]
    transit = base["transit_plan"]
    dest_name = dest.get("name", "Destination")

    prompt = f"""
You are Trip75's Google AI Student Travel Agent. Plan a realistic, actionable {days}-day trip to {dest_name} ({dest.get('state', '')}) for a college group.

GROUP INPUTS:
- Members ({len(profiles)}): {json.dumps(member_brief)}
- Group lowest daily budget cap: ₹{min_budget}/day (avg ₹{avg_budget}/day)
- Preferred stay style: {stay_pref}
- Chosen transport mode: {transport_mode} (resolved: {transit['recommended_mode']})
- Distance & computed transit from group cities: {json.dumps(transit['per_city'])}
- Destination attractions: {dest.get('attractions', '')}
- Destination activities: {dest.get('activities', '')}
- Extra group instructions: {user_notes or 'None — balance fun, safety, and college budget.'}

Return ONLY valid JSON with this exact schema:
{{
  "summary": "2-3 sentence overview tailored to this squad, their starting cities, budget, and transport mode.",
  "transit_advice": "Realistic step-by-step transit plan (boarding city/station/airport, departure timing, how friends from different cities meet up, approximate cost).",
  "hotels": [
    {{
      "name": "Real or realistic student-friendly hotel/hostel name in {dest_name}",
      "type": "Hostel / Dorm / Budget Hotel / Resort",
      "area": "Specific neighborhood near key spots",
      "price_per_night": "₹X–₹Y per night/bed",
      "why": "Why it fits this squad's budget and group size"
    }}
  ],
  "days": [
    {{
      "day": 1,
      "plan": {{
        "Morning": "...",
        "Afternoon": "...",
        "Evening": "...",
        "Night": "..."
      }},
      "budget": 1800
    }}
  ],
  "packing": ["item 1", "item 2", "item 3", "item 4", "item 5", "item 6"]
}}
Ensure Day 1 reflects arrival by {transit['recommended_mode']} (~{transit['avg_hours']}h) and Day {days} reflects return departure. Include 3 hotels and exactly {days} days.
"""
    try:
        raw = _generate(prompt, api_key=api_key, json_mode=True)
        data = _extract_json(raw) if raw else None
        if not data or not isinstance(data.get("days"), list):
            return base

        # Merge AI output safely with grounded transit math
        base["mode_used"] = "Google Gemini AI Agent"
        if data.get("summary"):
            base["summary"] = str(data["summary"])
        if data.get("transit_advice"):
            base["transit_advice"] = str(data["transit_advice"])
        if isinstance(data.get("hotels"), list) and data["hotels"]:
            base["hotels"] = data["hotels"][:4]
        if len(data["days"]) >= 1:
            base["days"] = data["days"]
        if isinstance(data.get("packing"), list) and data["packing"]:
            base["packing"] = data["packing"]
        return base
    except Exception:
        return base

# ---- Internet + Google AI Destination Enrichment ----

def _web_lookup_place(name: str, state: str = "") -> dict:
    """Pull live coordinates & short summary from OpenStreetMap + Wikipedia."""
    info = {"lat": None, "lon": None, "display": "", "summary": ""}
    try:
        import requests
        headers = {"User-Agent": "Trip75StudentTravelApp/1.0"}
        q = f"{name}, {state}, India" if state else f"{name}, India"
        r = requests.get(
            "https://nominatim.openstreetmap.org/search",
            params={"q": q, "format": "json", "limit": 1},
            headers=headers,
            timeout=5,
        )
        if r.ok and r.json():
            hit = r.json()[0]
            info["lat"] = float(hit["lat"])
            info["lon"] = float(hit["lon"])
            info["display"] = str(hit.get("display_name", ""))
    except Exception:
        pass

    try:
        import requests
        slug = name.strip().replace(" ", "_")
        w = requests.get(
            f"https://en.wikipedia.org/api/rest_v1/page/summary/{slug}",
            headers={"User-Agent": "Trip75StudentTravelApp/1.0"},
            timeout=5,
        )
        if w.ok:
            info["summary"] = str(w.json().get("extract", ""))[:500]
    except Exception:
        pass

    return info

def fetch_destination_details(name: str, state: str = "", nearest_hub: str = "",
                              starting_city: str = "Bangalore", api_key: str = "") -> dict:
    """Use internet lookup (OSM + Wikipedia) + Google Gemini AI to auto-fill all destination fields."""
    web = _web_lookup_place(name, state)
    base = {
        "name": name.strip(),
        "state": state.strip() or "India",
        "nearest_hub": nearest_hub.strip() or f"{name.strip()} Bus/Rail Hub",
        "budget_per_day": 1500,
        "travel_hours": 10,
        "interests": "nature,photography,culture",
        "food_suitability": "veg,non-veg",
        "accommodation": "homestay",
        "activities": "sightseeing,local-food,walking-tours",
        "attractions": f"{name.strip()} Viewpoint,Local Market",
        "weather": "cold",
        "best_season": "Oct-Mar",
        "safety": 4,
        "hidden_gem": True,
        "lat": web["lat"],
        "lon": web["lon"],
        "starting_city": starting_city,
    }

    if not _get_key(api_key):
        return base

    prompt = f"""
You are a travel data curator for Indian college students. Fill structured metadata for the destination below using the live web context and your knowledge.

INPUT:
- Place Name: {name}
- User-provided State (may be blank): {state}
- User-provided Nearest Station/Airport (may be blank): {nearest_hub}
- Squad Starting City: {starting_city}
- OpenStreetMap Lookup: {web['display']} (lat={web['lat']}, lon={web['lon']})
- Wikipedia Summary: {web['summary']}

Return ONLY valid JSON with these exact keys:
{{
  "state": "Indian state or UT name",
  "nearest_hub": "Closest major railway station / airport / bus hub",
  "budget_per_day": 1500,
  "travel_hours": 10,
  "interests": "comma-separated lowercase tags from: beach,mountains,adventure,nature,photography,culture,history,food,spirituality,party",
  "food_suitability": "veg,non-veg or veg,veg-only or veg,veg-friendly",
  "accommodation": "one of: dorm, hostel, hotel, resort, homestay",
  "activities": "2-3 comma-separated activities e.g. trekking,kayaking,cafes",
  "attractions": "2-3 comma-separated top attractions",
  "weather": "one of: sunny, cold, hot, rainy",
  "best_season": "e.g. Oct-Mar or Mar-Jun",
  "safety": 4,
  "hidden_gem": true,
  "lat": 15.0,
  "lon": 74.0
}}
Respect user-provided state or nearest_hub if non-empty. Keep budget_per_day realistic for Indian college students (INR).
"""
    try:
        raw = _generate(prompt, api_key=api_key, json_mode=True)
        data = _extract_json(raw) if raw else None
        if not data:
            return base
        for k in ("state", "nearest_hub", "interests", "food_suitability",
                  "accommodation", "activities", "attractions", "weather", "best_season"):
            if data.get(k):
                base[k] = str(data[k]).strip()
        if state.strip():
            base["state"] = state.strip()
        if nearest_hub.strip():
            base["nearest_hub"] = nearest_hub.strip()
        for k in ("budget_per_day", "travel_hours", "safety"):
            if data.get(k) is not None:
                base[k] = int(float(data[k]))
        if "hidden_gem" in data:
            base["hidden_gem"] = bool(data["hidden_gem"])
        if base["lat"] is None and data.get("lat") is not None and data.get("lon") is not None:
            base["lat"] = float(data["lat"])
            base["lon"] = float(data["lon"])
        return base
    except Exception:
        return base
