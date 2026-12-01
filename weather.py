"""Simulated weather (sample data only) + student activity advice."""
import pandas as pd
from pathlib import Path

CSV = Path(__file__).parent / "data" / "destinations.csv"

ACTIVITIES = {
    "sunny": [
        "Beach sports & sunset chilling",
        "Outdoor campus photowalk",
        "Scooter & cycling rentals",
        "Night flea markets & food stalls",
    ],
    "rainy": [
        "Cozy cafes & hot chai sessions",
        "Indoor board games & card games",
        "Art galleries & historic indoor museums",
        "Scenic misty drives & rain photography",
    ],
    "cold": [
        "Campfire & acoustic guitar circle",
        "Hot spring dips & local mountain stew",
        "Snow play & winter scenic trekking",
        "Heated hostel dorm movie marathon",
    ],
    "hot": [
        "Early morning sunrise excursions",
        "Swimming pool & waterfall dives",
        "Late evening street food crawls",
        "Air-conditioned historical tours & museums",
    ],
}

CONDITION_TEMPS = {
    "sunny": 28,
    "cold": 8,
    "hot": 33,
    "rainy": 21,
}

def get_weather(dest_name: str) -> dict:
    """Return simulated weather for a destination based on destinations.csv or defaults."""
    cond = "sunny"
    temp = 26

    # Specific presets
    special = {
        "Manali": (5, "cold"),
        "Goa": (29, "sunny"),
        "Leh": (2, "cold"),
        "Spiti": (1, "cold"),
        "Agra": (34, "hot"),
        "Varanasi": (32, "hot"),
        "Darjeeling": (11, "rainy"),
        "Munnar": (16, "cold"),
        "Rishikesh": (22, "sunny"),
    }

    if dest_name in special:
        temp, cond = special[dest_name]
    else:
        try:
            if CSV.exists():
                df = pd.read_csv(CSV)
                match = df[df["name"].str.lower() == str(dest_name).strip().lower()]
                if not match.empty:
                    cond = str(match.iloc[0].get("weather", "sunny")).lower()
                    temp = CONDITION_TEMPS.get(cond, 24)
        except Exception:
            pass

    return {
        "destination": dest_name,
        "temp_c": temp,
        "condition": cond,
    }

def suggest_activities(dest_name: str) -> list:
    w = get_weather(dest_name)
    return ACTIVITIES.get(w["condition"], ACTIVITIES["sunny"])
