"""Trip cost estimation and split math."""

# Default per-day rates (INR) for a college student trip
DEFAULT_RATES = {
    "transport": 900,      # shared cab / train / bus share per day
    "accommodation": 1200, # dorm / PG / hostel share per day
    "food": 700,           # 3 meals + street food per day
    "activities": 400,     # tickets, entries, rentals per day
    "misc": 300,           # snacks, emergency buffer per day
}

def estimate(days: int, people: int, rates: dict | None = None) -> dict:
    """Return category totals, grand total, and per-person cost."""
    d = max(1, int(days))
    p = max(1, int(people))
    r = rates or DEFAULT_RATES
    cats = {k: int(v) * d for k, v in r.items()}
    per_person = sum(cats.values())
    total = per_person * p
    return {
        "categories": cats,
        "total": total,
        "per_person": per_person,
        "days": d,
        "people": p,
    }

def split_equal(amount: float, n: int) -> list:
    """Equal split; last person absorbs rounding remainder so sum == amount."""
    if n <= 0:
        return []
    if n == 1:
        return [round(float(amount), 2)]
    amt = round(float(amount), 2)
    base = round(amt / n, 2)
    splits = [base] * n
    splits[-1] = round(amt - base * (n - 1), 2)
    return splits

def split_percent(amount: float, percents: list) -> list:
    """Split by percentages (list should sum to ~100)."""
    if not percents:
        return []
    amt = round(float(amount), 2)
    s = sum(percents) or 100.0
    splits = [round(amt * float(p) / s, 2) for p in percents]
    # Reconcile rounding difference on the last item
    diff = round(amt - sum(splits), 2)
    splits[-1] = round(splits[-1] + diff, 2)
    return splits

def split_custom(amount: float, shares: list) -> list:
    """Split by absolute shares, e.g. [2,1,1] → 50/25/25."""
    if not shares:
        return []
    amt = round(float(amount), 2)
    s = sum(shares) or 1.0
    splits = [round(amt * float(sh) / s, 2) for sh in shares]
    diff = round(amt - sum(splits), 2)
    splits[-1] = round(splits[-1] + diff, 2)
    return splits
