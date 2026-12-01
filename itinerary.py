"""Day-wise itinerary builder with transport timing, hotel picks, and packing list."""
import distance

SLOTS = ["Morning", "Afternoon", "Evening", "Night"]

def recommend_stays(dest_name: str, stay_pref: str = "hostel", per_day_budget: int = 1800) -> list:
    """Offline student-friendly stay recommendations tailored to budget & stay style."""
    stay_tier = (stay_pref or "hostel").lower()
    attr_hub = f"Central {dest_name}"
    dorm_rate = max(450, min(900, int(per_day_budget * 0.35)))
    hotel_rate = max(1200, min(2800, int(per_day_budget * 0.65)))
    resort_rate = max(2400, int(per_day_budget * 0.95))

    picks = [
        {
            "name": f"Zostel / Backpacker Hostel {dest_name}",
            "type": "Dorm / Hostel",
            "area": f"Near {attr_hub} & transit hub",
            "price_per_night": f"₹{dorm_rate}–₹{dorm_rate + 250}/bed",
            "why": "Social common rooms, free Wi-Fi, locker storage, and ideal for college groups.",
        },
        {
            "name": f"The Hosteller / Vibe Stay {dest_name}",
            "type": "Private Quad / Hostel",
            "area": "Walkable student cafe belt",
            "price_per_night": f"₹{hotel_rate}–₹{hotel_rate + 500}/room (4-share)",
            "why": "Balanced comfort with group 4-bed rooms and late check-in friendly reception.",
        },
        {
            "name": f"{dest_name} Courtyard Homestay & Suites",
            "type": "Budget Hotel / Homestay" if stay_tier in ("dorm", "hostel", "homestay") else "Resort / Boutique Hotel",
            "area": "Quiet scenic neighborhood",
            "price_per_night": f"₹{resort_rate if stay_tier == 'resort' else hotel_rate + 400}/night",
            "why": "Best when squad wants private rooms, breakfast included, and secure parking.",
        },
    ]
    # Put matching preference first
    if stay_tier in ("hotel", "resort"):
        return [picks[2], picks[1], picks[0]]
    return picks

def build(dest: dict, days: int, people: int,
          starting_cities: list | None = None,
          transport_mode: str = "Auto",
          stay_pref: str = "hostel",
          food_pref: str = "any") -> dict:
    """
    dest: a row dict from destinations.csv
    Returns structured offline itinerary with transit_plan, hotels, days, packing, and budget.
    """
    dest_name = str(dest.get("name", "Destination"))
    raw_acts = str(dest.get("activities", "sightseeing,local food")).split(",")
    acts = [a.strip() for a in raw_acts if a.strip()] or ["Explore surroundings", "Local photography"]

    raw_attrs = str(dest.get("attractions", "City Center,Market")).split(",")
    attrs = [a.strip() for a in raw_attrs if a.strip()] or ["Town Square", "Scenic viewpoint"]

    per_day_budget = int(dest.get("budget_per_day", 1500) or 1500)
    num_days = max(2, int(days))
    num_people = max(1, int(people))

    origins = starting_cities or ["Bangalore"]
    transit = distance.group_transit_summary(
        origins, dest_name, transport_mode, per_day_budget,
        float(dest.get("travel_hours", 12) or 12), row_distances=dest
    )
    mode = transit["recommended_mode"]
    hrs = transit["avg_hours"]
    km_str = f"{transit['avg_km']} km" if transit["avg_km"] else f"~{hrs}h"
    hub = str(dest.get("nearest_hub") or f"{dest_name} Hub")

    food_note = "pure-veg / veg-friendly spots" if "veg" == str(food_pref).lower() else "local student-budget eateries"

    days_out = []
    for d in range(1, num_days + 1):
        if d == 1:
            arrival_msg = (
                f"Arrive at {hub} via {mode} ({km_str}, ~{hrs}h from {transit['primary_city']}) & check into stay"
                if hrs <= 10
                else f"Overnight {mode} arrival at {hub} ({km_str}, ~{hrs}h) — early check-in & freshen up"
            )
            plan = {
                "Morning": arrival_msg,
                "Afternoon": f"Rent local scooters/cabs & explore {attrs[0]}",
                "Evening": f"Sunset hangout & group dinner at {food_note}",
                "Night": "Squad chill at common room & finalize Day 2 timings",
            }
        elif d == num_days:
            plan = {
                "Morning": f"Final visit to {attrs[-1]} + souvenir shopping",
                "Afternoon": f"Check out of stay & head toward {hub}",
                "Evening": f"Board return {mode} back to {transit['primary_city']} (~{hrs}h)",
                "Night": "Rest in transit / settle split bills on Trip75",
            }
        else:
            act = acts[(d - 2) % len(acts)]
            at1 = attrs[(d - 2) % len(attrs)]
            at2 = attrs[(d - 1) % len(attrs)]
            plan = {
                "Morning": f"Early start: {act} around {at1} (beat tourist crowds)",
                "Afternoon": f"Lunch at {food_note} + explore {at2}",
                "Evening": "Golden-hour photo walk + local street market crawl",
                "Night": "Bonfire / board games / café hopping with the squad",
            }
        days_out.append({"day": d, "plan": plan, "budget": per_day_budget})

    packing = [
        "College ID card & Government Photo ID (2 hard copies)",
        "Power bank (10,000+ mAh) & multi-pin charging extension",
        "Comfortable walking sneakers / trekking shoes",
        "Lightweight rain jacket / layer based on weather",
        "Personal medical kit (paracetamol, ORS, motion sickness)",
        "Cash in small notes + UPI offline backup",
        f"Transit essentials for {mode} (neck pillow, earbuds, water bottle)",
    ]

    hotels = recommend_stays(dest_name, stay_pref, per_day_budget)
    stay_total = per_day_budget * num_days
    transit_cost = transit["avg_round_trip_cost"]

    return {
        "mode_used": "Offline Python Planner",
        "destination": dest_name,
        "summary": (
            f"{num_days}-day trip to {dest_name} for {num_people} students traveling by {mode} "
            f"({km_str}, ~{hrs}h). Stay budget tuned for {stay_pref} and {food_note}."
        ),
        "transit_plan": transit,
        "hotels": hotels,
        "days": days_out,
        "packing": packing,
        "per_day_per_person": per_day_budget,
        "transit_per_person": transit_cost,
        "total_per_person": stay_total + transit_cost,
        "total_budget": (stay_total + transit_cost) * num_people,
    }
