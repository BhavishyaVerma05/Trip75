"""Simple Haversine distance & student transit estimator (no external API needed)."""
import math

# Major cities stored explicitly as columns in data/destinations.csv
MAJOR_CITIES = [
    "Delhi", "Mumbai", "Bangalore", "Hyderabad", "Chennai", "Kolkata", "Pune"
]

# Approximate (lat, lon) coordinates for Indian college hubs & all 50 destinations
COORDS = {
    # Major starting cities & college towns
    "bangalore": (12.9716, 77.5946),
    "bengaluru": (12.9716, 77.5946),
    "delhi": (28.6139, 77.2090),
    "new delhi": (28.6139, 77.2090),
    "mumbai": (19.0760, 72.8777),
    "pune": (18.5204, 73.8567),
    "hyderabad": (17.3850, 78.4867),
    "chennai": (13.0827, 80.2707),
    "kolkata": (22.5726, 88.3639),
    "ahmedabad": (23.0225, 72.5714),
    "chandigarh": (30.7333, 76.7794),
    "lucknow": (26.8467, 80.9462),
    "indore": (22.7196, 75.8577),
    "bhopal": (23.2599, 77.4126),
    "nagpur": (21.1458, 79.0882),
    "kochi": (9.9312, 76.2673),
    "surat": (21.1702, 72.8311),
    "patna": (25.5941, 85.1376),
    "bhubaneswar": (20.2961, 85.8245),
    "guwahati": (26.1445, 91.7362),
    "pilani": (28.3670, 75.6033),
    "vellore": (12.9165, 79.1325),
    "manipal": (13.3525, 74.7928),
    "roorkee": (29.8543, 77.8880),
    "kharagpur": (22.3460, 87.2320),
    "kanpur": (26.4499, 80.3319),
    "mysore": (12.2958, 76.6394),
    "coimbatore": (11.0168, 76.9558),
    "trichy": (10.7905, 78.7047),
    "warangal": (17.9689, 79.5941),
    # 50 destinations from destinations.csv
    "goa": (15.2993, 74.1240),
    "manali": (32.2432, 77.1892),
    "darjeeling": (27.0410, 88.2663),
    "agra": (27.1767, 78.0081),
    "jaipur": (26.9124, 75.7873),
    "udaipur": (24.5854, 73.7125),
    "rishikesh": (30.0869, 78.2676),
    "nainital": (29.3919, 79.4542),
    "shimla": (31.1048, 77.1734),
    "mussoorie": (30.4598, 78.0644),
    "ooty": (11.4102, 76.6950),
    "coorg": (12.3375, 75.8069),
    "munnar": (10.0889, 77.0595),
    "alleppey": (9.4981, 76.3388),
    "andaman": (11.6234, 92.7265),
    "kovalam": (8.4004, 76.9787),
    "pondicherry": (11.9416, 79.8083),
    "hampi": (15.3350, 76.4600),
    "madurai": (9.9252, 78.1198),
    "amritsar": (31.6340, 74.8723),
    "srinagar": (34.0837, 74.7973),
    "leh": (34.1526, 77.5771),
    "spiti": (32.2461, 78.0349),
    "ziro": (27.5449, 93.8196),
    "shillong": (25.5788, 91.8933),
    "varanasi": (25.3176, 82.9739),
    "haridwar": (29.9457, 78.1642),
    "dehradun": (30.3165, 78.0322),
    "pushkar": (26.4899, 74.5511),
    "khajuraho": (24.8318, 79.9199),
    "kasol": (32.0100, 77.3150),
    "mcleod ganj": (32.2426, 76.3213),
    "gokarna": (14.5479, 74.3188),
    "varkala": (8.7379, 76.7163),
    "kodaikanal": (10.2381, 77.4892),
    "lonavala": (18.7557, 73.4091),
    "mahabaleshwar": (17.9307, 73.6477),
    "mount abu": (24.5926, 72.7156),
    "jaisalmer": (26.9157, 70.9083),
    "jodhpur": (26.2389, 73.0243),
    "bir billing": (32.0493, 76.7235),
    "tirthan valley": (31.6416, 77.3452),
    "lansdowne": (29.8377, 78.6871),
    "chikmagalur": (13.3161, 75.7720),
    "wayanad": (11.6854, 76.1320),
    "yercaud": (11.7748, 78.2097),
    "pachmarhi": (22.4674, 78.4346),
    "gangtok": (27.3314, 88.6138),
    "tawang": (27.5861, 91.8594),
    "rann of kutch": (23.7337, 69.8597),
    "chopta": (30.4760, 79.2116),
    "kausani": (29.8445, 79.6039),
    "gandikota": (14.8153, 78.2869),
    "majuli": (26.9500, 94.1667),
    "valparai": (10.3269, 76.9512),
    "bhandardara": (19.5345, 73.7600),
}

MODES = ["Auto", "Train", "Bus", "Flight", "Roadtrip / Car"]

def known_cities() -> list:
    return sorted({k.title() for k in COORDS})

def _lookup(city: str):
    if not city:
        return None
    key = city.strip().lower()
    if key in COORDS:
        return COORDS[key]
    for name, coord in COORDS.items():
        if name in key or key in name:
            return coord
    return None

def register_coords(name: str, lat: float, lon: float):
    """Cache coordinates in memory for newly added destinations."""
    if name and lat is not None and lon is not None:
        COORDS[name.strip().lower()] = (float(lat), float(lon))

def km_between(origin: str, destination: str, dest_coords: tuple | None = None) -> int | None:
    """Estimated road/rail distance in km using Haversine × 1.22 route factor."""
    c1 = _lookup(origin)
    c2 = dest_coords if dest_coords else _lookup(destination)
    if not c1 or not c2:
        return None
    lat1, lon1 = map(math.radians, c1)
    lat2, lon2 = map(math.radians, c2)
    dlat, dlon = lat2 - lat1, lon2 - lon1
    a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    great_circle = 6371.0 * 2 * math.asin(math.sqrt(a))
    factor = 1.0 if destination.strip().lower() == "andaman" else 1.22
    return max(10, round(great_circle * factor))

def major_city_distances(destination: str, dest_coords: tuple | None = None) -> dict:
    """Return {City: km} for all 7 major Indian cities."""
    return {city: km_between(city, destination, dest_coords=dest_coords) for city in MAJOR_CITIES}

def recommend_mode(km: int | None, budget_per_day: float = 2000) -> str:
    """Pick the most practical student transport mode for a given distance."""
    if km is None:
        return "Train"
    if km <= 350:
        return "Bus"
    if km <= 1200:
        return "Train"
    return "Flight" if budget_per_day >= 2400 else "Train"

def estimate_transit(km: int | None, mode: str = "Auto", budget_per_day: float = 2000,
                     fallback_hours: float = 12.0, dest_name: str = "") -> dict:
    """Return travel_hours, mode_used, and estimated round-trip fare (INR/person)."""
    is_island = dest_name.strip().lower() == "andaman"
    if is_island and mode in ("Auto", "Bus", "Train", "Roadtrip / Car"):
        chosen = "Flight"
    elif mode == "Auto":
        chosen = recommend_mode(km, budget_per_day)
    else:
        chosen = mode

    if km is None:
        hours = round(float(fallback_hours), 1)
        km_est = round(hours * 50)
    else:
        km_est = km
        if chosen == "Flight":
            hours = round(km / 650.0 + 3.0, 1)
        elif chosen == "Train":
            hours = round(km / 58.0 + 1.0, 1)
        elif chosen == "Roadtrip / Car":
            hours = round(km / 52.0 + 0.5, 1)
        else:  # Bus
            hours = round(km / 45.0 + 0.5, 1)

    if chosen == "Flight":
        round_trip_cost = round(max(6500, km_est * 7.0), -2)
    elif chosen == "Train":
        round_trip_cost = round(max(800, km_est * 2.0), -1)
    elif chosen == "Roadtrip / Car":
        round_trip_cost = round(max(1000, km_est * 2.6), -1)
    else:  # Bus
        round_trip_cost = round(max(900, km_est * 3.0), -1)

    return {
        "km": km,
        "mode": chosen,
        "hours": hours,
        "round_trip_cost": int(round_trip_cost),
    }

def group_transit_summary(origins: list, destination: str, mode: str = "Auto",
                          budget_per_day: float = 2000, fallback_hours: float = 12.0,
                          row_distances: dict | None = None) -> dict:
    """Compute distance & transit breakdown for all starting cities in a squad.
    Uses CSV major-city distances when available, else Haversine math.
    """
    clean_origins = [o.strip() for o in origins if o and o.strip()] or ["Bangalore"]
    unique_origins = list(dict.fromkeys(clean_origins))

    per_city = []
    for city in unique_origins:
        km = None
        if row_distances:
            csv_key = f"dist_{city.strip().lower()}_km"
            val = row_distances.get(csv_key)
            if val is not None and str(val).strip() != "":
                try:
                    km = int(float(val))
                except (ValueError, TypeError):
                    km = None
        if km is None:
            km = km_between(city, destination)
        t = estimate_transit(km, mode, budget_per_day, fallback_hours, destination)
        per_city.append({"city": city, **t})

    known_kms = [p["km"] for p in per_city if p["km"] is not None]
    avg_km = round(sum(known_kms) / len(known_kms)) if known_kms else None
    avg_hours = round(sum(p["hours"] for p in per_city) / len(per_city), 1)
    avg_cost = round(sum(p["round_trip_cost"] for p in per_city) / len(per_city))
    primary = per_city[0]

    return {
        "primary_city": primary["city"],
        "avg_km": avg_km,
        "avg_hours": avg_hours,
        "avg_round_trip_cost": avg_cost,
        "recommended_mode": primary["mode"],
        "per_city": per_city,
    }
