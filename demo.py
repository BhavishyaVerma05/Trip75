"""One-click demo seeder & CLI walkthrough for Trip75."""
import database as db
import utils, attendance, compatibility, recommendation, expense, vote, ai

DEMO_USERS = [
    ("demo_aarav", "aarav@campus.edu", {
        "name": "Aarav Mehta", "college": "BITS Pilani", "attendance": 83.5,
        "min_attendance": 75.0, "budget": 2200, "food": "non-veg",
        "accommodation": "hostel", "interests": "beach,party,photography,food",
        "starting_city": "Bangalore", "available_dates": "2026-12-12 to 2026-12-16",
        "accessibility": "", "emergency_contact": "Raj Mehta · +91-98765-43210",
    }),
    ("demo_diya", "diya@campus.edu", {
        "name": "Diya Nair", "college": "BITS Pilani", "attendance": 79.0,
        "min_attendance": 75.0, "budget": 2000, "food": "veg",
        "accommodation": "hostel", "interests": "beach,nature,food,photography",
        "starting_city": "Bangalore", "available_dates": "2026-12-12 to 2026-12-16",
        "accessibility": "", "emergency_contact": "Suresh Nair · +91-98111-22334",
    }),
    ("demo_kabir", "kabir@campus.edu", {
        "name": "Kabir Joshi", "college": "COEP Pune", "attendance": 76.5,
        "min_attendance": 75.0, "budget": 2500, "food": "any",
        "accommodation": "dorm", "interests": "beach,adventure,party",
        "starting_city": "Pune", "available_dates": "2026-12-12 to 2026-12-16",
        "accessibility": "", "emergency_contact": "Anita Joshi · +91-97654-11223",
    }),
    ("demo_meera", "meera@campus.edu", {
        "name": "Meera Reddy", "college": "IIIT Hyderabad", "attendance": 87.0,
        "min_attendance": 75.0, "budget": 1900, "food": "veg",
        "accommodation": "hostel", "interests": "beach,culture,nature,food",
        "starting_city": "Hyderabad", "available_dates": "2026-12-12 to 2026-12-16",
        "accessibility": "", "emergency_contact": "Kiran Reddy · +91-99001-88776",
    }),
]

DEMO_GROUP_NAME = "Sem-Break Goa Squad (Demo)"

def seed_demo() -> dict:
    """Create demo users, profiles, squad, expenses, and votes idempotently.
    Returns the primary demo user dict (demo_aarav) ready for session login.
    """
    pwd_hash = utils.hash_password("demo123")
    uids = []
    for uname, email, prof in DEMO_USERS:
        existing = db.find_user_by_username(uname)
        if existing:
            uid = existing["id"]
        else:
            uid = db.signup(uname, pwd_hash, email)
        db.save_profile(uid, prof)
        uids.append(uid)

    primary_uid = uids[0]
    existing_groups = db.my_groups(primary_uid)
    demo_grp = next((g for g in existing_groups if g["name"] == DEMO_GROUP_NAME), None)

    if demo_grp:
        gid = demo_grp["id"]
    else:
        gid = db.create_group(DEMO_GROUP_NAME, primary_uid)
        for uid in uids[1:]:
            db.add_member(gid, uid)

        # Seed realistic shared expenses
        e1 = db.add_expense(gid, "Zostel Goa 4-Bed Dorm Deposit", 6400, uids[0], "equal", {})
        db.add_expense(gid, "Konkan Train Tickets", 4400, uids[2], "equal", {})
        db.add_expense(gid, "Scooter Rentals & Fuel", 2000, uids[1], "equal", {})
        db.add_payment(e1, uids[3], 1600)

        # Seed squad votes
        vote.cast(gid, uids[0], "Goa")
        vote.cast(gid, uids[1], "Goa")
        vote.cast(gid, uids[2], "Manali")
        vote.cast(gid, uids[3], "Goa")

    return db.login("demo_aarav", pwd_hash)

def run_cli_demo():
    """Print an end-to-end walkthrough of Trip75 in the terminal."""
    user = seed_demo()
    groups = db.my_groups(user["id"])
    grp = next(g for g in groups if g["name"] == DEMO_GROUP_NAME)
    members = db.group_members(grp["id"])
    names = {m[0]: m[1] for m in members}

    print("=" * 64)
    print(f"TRIP75 LIVE DEMO — {grp['name']}")
    print("=" * 64)
    print("Squad:", ", ".join(f"{m[2]['name']} ({m[2]['starting_city']})" for m in members))

    # 1. Attendance check
    att = attendance.analyze(79.0, 120, 75.0, 4, 5)
    print(f"\n[1] Attendance Check (Diya @ 79%): Projected {att['projected']}% | Safe Leave: {att['safe_leave_days']}d | Eligible: {att['eligible']}")

    # 2. Compatibility
    comp = compatibility.score_group([m[2] for m in members])
    print(f"[2] Squad Harmony: {comp['happiness']}/100 | Scores: {comp['scores']}")

    # 3. Distance-aware Recommendations
    origins = [m[2]["starting_city"] for m in members]
    top = recommendation.rank({
        "interests": ["beach", "nature", "food"],
        "budget_cap": 2200,
        "starting_cities": origins,
        "transport_mode": "Auto",
    }, 3)
    print("\n[3] Top 3 Distance-Aware Destinations:")
    for i, t in enumerate(top, 1):
        tr = t["transit"]
        print(f"    {i}. {t['name']} — Score {t['score']} | Avg {tr['avg_km']} km (~{tr['avg_hours']}h via {tr['recommended_mode']})")

    # 4. Expenses & Settlement
    exps, pays = db.expenses_of(grp["id"])
    bal = expense.compute_balances(exps, pays, list(names), names)
    settlements = expense.get_settlements(bal, names)
    print("\n[4] Expense Settlements:")
    for s in settlements:
        print(f"    • {s['from']} -> {s['to']}: ₹{s['amount']:.0f}")

    # 5. Full Trip Planner (Offline & AI)
    plan = ai.plan_full_trip(members, top[0]["row"], days=4, transport_mode="Train", stay_pref="hostel", use_ai=ai.has_api_key())
    print(f"\n[5] Trip Planner ({plan['mode_used']}):")
    print(f"    Summary: {plan['summary']}")
    print(f"    Top Stay Pick: {plan['hotels'][0]['name']} ({plan['hotels'][0]['price_per_night']})")
    print(f"    Day 1 Morning: {plan['days'][0]['plan']['Morning']}")
    print("=" * 64)

if __name__ == "__main__":
    run_cli_demo()
