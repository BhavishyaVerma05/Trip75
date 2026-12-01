"""Rank destinations against group preferences, distance, hidden gems & preferred spots."""
import csv
import pandas as pd
from pathlib import Path
import distance

CSV = Path(__file__).parent / "data" / "destinations.csv"

CSV_FIELDS = [
    "name", "state", "budget_per_day", "travel_hours", "interests",
    "food_suitability", "accommodation", "activities", "attractions",
    "weather", "best_season", "safety", "family_friendly", "nearest_hub",
    "dist_delhi_km", "dist_mumbai_km", "dist_bangalore_km",
    "dist_hyderabad_km", "dist_chennai_km", "dist_kolkata_km", "dist_pune_km",
    "hidden_gem", "preferred",
]

def load() -> pd.DataFrame:
    df = pd.read_csv(CSV)
    df["budget_per_day"] = pd.to_numeric(df["budget_per_day"], errors="coerce").fillna(1500).astype(int)
    df["travel_hours"] = pd.to_numeric(df["travel_hours"], errors="coerce").fillna(12).astype(int)
    df["safety"] = pd.to_numeric(df["safety"], errors="coerce").fillna(4).astype(int)
    if "hidden_gem" not in df.columns:
        df["hidden_gem"] = "no"
    if "preferred" not in df.columns:
        df["preferred"] = "no"
    df["hidden_gem"] = df["hidden_gem"].fillna("no").astype(str)
    df["preferred"] = df["preferred"].fillna("no").astype(str)
    return df

def _split(s):
    return {w.strip().lower() for w in str(s).split(",") if w.strip()}

def _score_all(group: dict, exclude: list | None = None) -> tuple[list, list]:
    """Score every non-excluded destination; return (within_limit, over_limit)."""
    df = load()
    excluded = {str(x).strip().lower() for x in (exclude or []) if str(x).strip()}

    raw_interests = group.get("interests", [])
    if isinstance(raw_interests, str):
        gi = _split(raw_interests)
    else:
        gi = {w.strip().lower() for w in raw_interests if str(w).strip()}

    budget_cap = float(group.get("budget_cap", 5000) or 5000)
    max_travel = float(group.get("max_travel_hours", 30) or 30)
    food_pref = str(group.get("food", "any") or "any").strip().lower()
    season_pref = str(group.get("season", "") or "").strip().lower()
    is_family = bool(group.get("family", False))
    starting_cities = group.get("starting_cities") or (
        [group["starting_city"]] if group.get("starting_city") else ["Bangalore"]
    )
    transport_mode = str(group.get("transport_mode", "Auto") or "Auto")

    within_limit = []
    over_limit = []

    for _, row in df.iterrows():
        dest_name = str(row["name"]).strip()
        if dest_name.lower() in excluded:
            continue

        score = 0.0
        reasons = []
        row_dict = row.to_dict()

        transit = distance.group_transit_summary(
            starting_cities, dest_name, transport_mode, budget_cap,
            float(row["travel_hours"]), row_distances=row_dict
        )
        th = float(transit["avg_hours"])
        km = transit["avg_km"]
        fits_transit = th <= max_travel

        # 1. Interests: up to 40 pts
        offered = _split(row["interests"])
        hit = gi & offered
        if gi:
            score += (len(hit) / max(len(gi), 1)) * 40.0
            if hit:
                reasons.append(f"matches {', '.join(sorted(hit))}")
        else:
            score += 25.0

        # 2. Budget: up to 25 pts
        bpd = float(row["budget_per_day"])
        if bpd <= budget_cap:
            score += 25.0
            reasons.append("within budget")
        else:
            diff = bpd - budget_cap
            score += max(0.0, 25.0 * (1.0 - diff / budget_cap))

        # 3. Distance / Travel time: up to 15 pts
        if fits_transit:
            score += 15.0 * (1.0 - 0.5 * (th / max(max_travel, 1.0)))
            if km:
                reasons.append(f"{km} km · ~{th}h by {transit['recommended_mode']}")
        else:
            reasons.append(f"over {int(max_travel)}h cap ({km} km · ~{th}h)" if km else f"over {int(max_travel)}h cap (~{th}h)")

        # 4. Food fit: up to 10 pts
        f = str(row["food_suitability"]).lower()
        if food_pref in ("any", "") or food_pref in f or "veg" in f:
            score += 10.0
            if food_pref != "any" and food_pref in f:
                reasons.append(f"good for {food_pref}")

        # 5. Season: up to 10 pts
        best_season = str(row["best_season"]).lower()
        if season_pref and season_pref in best_season:
            score += 10.0
            reasons.append("in prime travel season")
        elif not season_pref:
            score += 5.0

        # 6. Safety: 1-5 pts
        score += float(row["safety"])

        # 7. Family/vibe penalty if requested
        if is_family and str(row["family_friendly"]).lower() != "yes":
            score -= 10.0
            reasons.append("not ideal for family trips")

        # 8. User Preferred Location boost (+20 pts)
        is_pref = str(row.get("preferred", "no")).strip().lower() == "yes"
        if is_pref:
            score += 20.0
            reasons.insert(0, "⭐ Preferred Location")

        is_gem = str(row.get("hidden_gem", "no")).strip().lower() == "yes"

        row_dict["distance_km"] = km
        row_dict["est_travel_hours"] = th
        row_dict["recommended_mode"] = transit["recommended_mode"]
        row_dict["within_transit_limit"] = fits_transit
        row_dict["is_preferred"] = is_pref
        row_dict["is_hidden_gem"] = is_gem

        entry = {
            "name": dest_name,
            "score": round(max(0.0, score), 1),
            "reasons": reasons,
            "transit": transit,
            "is_hidden_gem": is_gem,
            "is_preferred": is_pref,
            "row": row_dict,
        }
        if fits_transit:
            within_limit.append(entry)
        else:
            over_limit.append(entry)

    within_limit.sort(key=lambda r: r["score"], reverse=True)
    over_limit.sort(key=lambda r: (r["row"]["est_travel_hours"], -r["score"]))
    return within_limit, over_limit

def rank(group: dict, top_n: int = 6, exclude: list | None = None) -> list:
    """Return top_n destinations strictly within max_travel_hours (or closest fallback)."""
    within_limit, over_limit = _score_all(group, exclude=exclude)
    return within_limit[:top_n] if within_limit else over_limit[:top_n]

def rank_with_gems(group: dict, top_n: int = 6, gem_n: int = 2, exclude: list | None = None) -> dict:
    """Return 6 top main recommendations + 2 special Hidden Gem picks (8 total)."""
    within_limit, over_limit = _score_all(group, exclude=exclude)

    fits_transit = bool(within_limit)
    main_picks = within_limit[:top_n] if within_limit else over_limit[:top_n]
    main_names = {m["name"] for m in main_picks}

    # Pick 2 Hidden Gems not already in main_picks (preferring those within transit cap)
    gem_candidates = [
        item for item in within_limit
        if item["is_hidden_gem"] and item["name"] not in main_names
    ]
    if len(gem_candidates) < gem_n:
        extra_gems = [
            item for item in over_limit
            if item["is_hidden_gem"] and item["name"] not in main_names and item not in gem_candidates
        ]
        gem_candidates.extend(extra_gems)

    gems = []
    for g in gem_candidates[:gem_n]:
        g_copy = dict(g)
        g_copy["reasons"] = ["✨ Hidden Gem · Peaceful & less crowded"] + list(g["reasons"])
        gems.append(g_copy)

    return {
        "main": main_picks,
        "gems": gems,
        "all": main_picks + gems,
        "fits_transit": fits_transit,
    }

def add_destination(dest: dict) -> tuple[bool, str]:
    """Append a user-recommended destination to data/destinations.csv."""
    name = str(dest.get("name", "")).strip()
    if not name:
        return False, "Destination name is required."

    df = load()
    if name.lower() in {str(n).strip().lower() for n in df["name"]}:
        return False, f"'{name}' already exists in destinations."

    travel_hrs = max(1, int(dest.get("travel_hours") or 8))
    user_city = str(dest.get("starting_city", "") or "").strip().lower()
    user_km = dest.get("distance_km")

    row = {
        "name": name,
        "state": str(dest.get("state", "India")).strip() or "India",
        "budget_per_day": max(300, int(dest.get("budget_per_day") or 1500)),
        "travel_hours": travel_hrs,
        "interests": str(dest.get("interests", "nature,photography")).strip() or "nature,photography",
        "food_suitability": str(dest.get("food_suitability", "veg,non-veg")).strip() or "veg,non-veg",
        "accommodation": str(dest.get("accommodation", "homestay")).strip() or "homestay",
        "activities": str(dest.get("activities", "sightseeing,local-food")).strip() or "sightseeing,local-food",
        "attractions": str(dest.get("attractions", f"{name} Viewpoint")).strip() or f"{name} Viewpoint",
        "weather": str(dest.get("weather", "cold")).strip().lower() or "cold",
        "best_season": str(dest.get("best_season", "Oct-Mar")).strip() or "Oct-Mar",
        "safety": max(1, min(5, int(dest.get("safety") or 4))),
        "family_friendly": "yes",
        "nearest_hub": str(dest.get("nearest_hub", f"{name} Bus/Rail Hub")).strip() or f"{name} Hub",
        "hidden_gem": "yes" if dest.get("hidden_gem", True) else "no",
        "preferred": "yes" if dest.get("preferred", True) else "no",
    }

    # Register coordinates if supplied (e.g. pulled via OpenStreetMap / Gemini)
    coords = None
    if dest.get("lat") is not None and dest.get("lon") is not None:
        try:
            lat, lon = float(dest["lat"]), float(dest["lon"])
            distance.register_coords(name, lat, lon)
            coords = (lat, lon)
        except (ValueError, TypeError):
            coords = None

    # Populate major-city distances via coordinates if known, or from user's provided km
    dists = distance.major_city_distances(name, dest_coords=coords)
    for city, km in dists.items():
        key = f"dist_{city.lower()}_km"
        if km is not None:
            row[key] = km
        elif user_city == city.lower() and user_km:
            row[key] = int(user_km)
        else:
            row[key] = ""

    # If user gave distance from their starting city and it's a major city, ensure it's saved
    if user_city and user_km and f"dist_{user_city}_km" in CSV_FIELDS:
        row[f"dist_{user_city}_km"] = int(user_km)

    existing_rows = df.to_dict(orient="records")
    existing_rows.append(row)

    with open(CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CSV_FIELDS, extrasaction="ignore")
        w.writeheader()
        w.writerows(existing_rows)

    return True, f"Added '{name}' to destinations.csv{' as a Preferred Location' if row['preferred'] == 'yes' else ''}!"

def delete_destination(name: str) -> bool:
    """Permanently remove a destination row from data/destinations.csv."""
    target = str(name).strip().lower()
    df = load()
    filtered = df[df["name"].str.strip().str.lower() != target]
    if len(filtered) == len(df):
        return False
    rows = filtered.to_dict(orient="records")
    with open(CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CSV_FIELDS, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    return True
