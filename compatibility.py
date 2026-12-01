"""Group compatibility: how well do members fit a trip together?"""

def _overlap(a: str, b: str) -> float:
    """Fraction of shared words between two comma-separated lists (0-1)."""
    sa = {w.strip().lower() for w in str(a).split(",") if w.strip()}
    sb = {w.strip().lower() for w in str(b).split(",") if w.strip()}
    if not sa and not sb:
        return 1.0
    if not sa or not sb:
        return 0.5
    if "any" in sa or "any" in sb:
        return 1.0
    union = sa | sb
    return len(sa & sb) / len(union) if union else 1.0

def score_group(members: list) -> dict:
    """
    members: list of profile dicts (keys: budget, food, accommodation,
             interests, attendance, min_attendance, available_dates)
    Returns per-dimension scores (0-100), reasons, and happiness /100.
    """
    clean_members = [m or {} for m in members]
    if len(clean_members) < 2:
        return {
            "scores": {"Budget": 100, "Food": 100, "Accommodation": 100, "Interests": 100, "Dates": 100, "Attendance": 100},
            "happiness": 100,
            "reasons": ["Add more friends to evaluate group compatibility dynamics."]
        }

    reasons = []

    # 1. Budget spread
    budgets = [float(m.get("budget") or 2000) for m in clean_members]
    max_b = max(budgets)
    min_b = min(budgets)
    spread = (max_b - min_b) / max_b if max_b > 0 else 0.0
    budget_score = max(0.0, 100.0 - spread * 100.0)
    if spread > 0.4:
        reasons.append(f"Budgets vary between ₹{int(min_b)} and ₹{int(max_b)}/day — agree on a shared cap.")

    # 2. Food overlap
    foods = [str(m.get("food") or "any").lower() for m in clean_members]
    n_pairs = len(foods) * (len(foods) - 1) / 2
    food_score = sum(
        _overlap(foods[i], foods[j])
        for i in range(len(foods))
        for j in range(i + 1, len(foods))
    ) / max(1.0, n_pairs) * 100.0
    if any(f in ("non-veg", "pork-friendly") for f in foods) and any(f in ("veg", "veg-only") for f in foods):
        reasons.append("Mix of vegetarian and non-vegetarian eaters — choose places with versatile dining.")

    # 3. Accommodation overlap
    accs = [str(m.get("accommodation") or "dorm").lower() for m in clean_members]
    acc_score = sum(
        _overlap(accs[i], accs[j])
        for i in range(len(accs))
        for j in range(i + 1, len(accs))
    ) / max(1.0, n_pairs) * 100.0

    # 4. Interests overlap
    ints = [str(m.get("interests") or "sightseeing,culture").lower() for m in clean_members]
    int_score = sum(
        _overlap(ints[i], ints[j])
        for i in range(len(ints))
        for j in range(i + 1, len(ints))
    ) / max(1.0, n_pairs) * 100.0

    # 5. Dates
    dates = [m.get("available_dates") for m in clean_members if m.get("available_dates")]
    if len(dates) == len(clean_members):
        date_score = 100.0
    else:
        date_score = 65.0
        reasons.append("Some members have not confirmed available dates yet.")

    # 6. Attendance safety
    inel = sum(
        1 for m in clean_members
        if float(m.get("attendance") or 75) < float(m.get("min_attendance") or 75)
    )
    att_score = max(0.0, 100.0 - inel * 30.0)
    if inel > 0:
        reasons.append(f"{inel} student(s) currently below mandatory attendance threshold.")

    scores = {
        "Budget": round(budget_score),
        "Food": round(food_score),
        "Accommodation": round(acc_score),
        "Interests": round(int_score),
        "Dates": round(date_score),
        "Attendance": round(att_score),
    }

    weights = {
        "Budget": 0.25,
        "Food": 0.10,
        "Accommodation": 0.10,
        "Interests": 0.20,
        "Dates": 0.15,
        "Attendance": 0.20,
    }

    happiness = round(sum(scores[k] * w for k, w in weights.items()))
    return {"scores": scores, "happiness": happiness, "reasons": reasons}
