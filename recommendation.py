"""Rank the 30-destination CSV against group preferences + real city distance."""
import pandas as pd
from pathlib import Path
import distance

CSV = Path(__file__).parent / "data" / "destinations.csv"

def load() -> pd.DataFrame:
    df = pd.read_csv(CSV)
    df["budget_per_day"] = pd.to_numeric(df["budget_per_day"], errors="coerce").fillna(1500).astype(int)
    df["travel_hours"] = pd.to_numeric(df["travel_hours"], errors="coerce").fillna(12).astype(int)
    df["safety"] = pd.to_numeric(df["safety"], errors="coerce").fillna(4).astype(int)
    return df

def _split(s):
    return {w.strip().lower() for w in str(s).split(",") if w.strip()}

def rank(group: dict, top_n: int = 5) -> list:
    """
    group: merged preferences dict with keys:
      interests (list), budget_cap (float, per person per day),
      food (str: 'veg'/'non-veg'/'any'), max_travel_hours (float),
      season (str e.g. 'winter'), family (bool),
      starting_cities (list[str]), transport_mode (str)
    Returns top_n dicts: name, score, reasons[], transit{}, row{}.
    """
    df = load()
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
    starting_cities = group.get("starting_cities") or ([group["starting_city"]] if group.get("starting_city") else ["Bangalore"])
    transport_mode = str(group.get("transport_mode", "Auto") or "Auto")

    results = []
    for _, row in df.iterrows():
        score = 0.0
        reasons = []
        dest_name = str(row["name"])

        # Real distance & transit time from squad's starting city(ies)
        row_dict = row.to_dict()
        transit = distance.group_transit_summary(
            starting_cities, dest_name, transport_mode, budget_cap,
            float(row["travel_hours"]), row_distances=row_dict
        )
        th = float(transit["avg_hours"])
        km = transit["avg_km"]

        # 1. Interests: up to 40 pts
        offered = _split(row["interests"])
        hit = gi & offered
        if gi:
            s = (len(hit) / max(len(gi), 1)) * 40.0
            score += s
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
        if th <= max_travel:
            # Slightly prefer closer spots within the cap
            closeness_bonus = max(0.0, 2.0 * (1.0 - th / max(max_travel, 1.0)))
            score += 13.0 + closeness_bonus
            if km:
                reasons.append(f"{km} km · ~{th}h by {transit['recommended_mode']}")
        else:
            score += max(0.0, 13.0 - (th - max_travel))
            reasons.append(f"far ({km} km · ~{th}h)" if km else "long travel — consider flight")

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

        row_dict["distance_km"] = km
        row_dict["est_travel_hours"] = th
        row_dict["recommended_mode"] = transit["recommended_mode"]

        results.append({
            "name": dest_name,
            "score": round(max(0.0, score), 1),
            "reasons": reasons,
            "transit": transit,
            "row": row_dict,
        })

    results.sort(key=lambda r: r["score"], reverse=True)
    return results[:top_n]
