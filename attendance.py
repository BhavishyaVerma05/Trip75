"""Attendance feasibility: can this student actually take the trip?"""
import math

def analyze(attendance: float, total_classes: int, min_required: float,
            leave_days: int, classes_per_day: int = 5) -> dict:
    """
    attendance      : current % (0-100)
    total_classes    : classes held so far this semester
    min_required     : college's minimum % to stay eligible
    leave_days       : days the student will be away (no classes)
    classes_per_day  : average classes per day (for projection)
    Returns a dict with current %, projected %, safe leave days,
    eligibility, and classes needed to recover.
    """
    att_pct = max(0.0, min(100.0, float(attendance)))
    tot_cls = max(1, int(total_classes))
    min_req = max(0.0, min(100.0, float(min_required)))
    l_days = max(0, int(leave_days))
    cpd = max(1, int(classes_per_day))

    attended = round(tot_cls * att_pct / 100.0)
    projected_total = tot_cls + l_days * cpd
    projected = round((attended / projected_total * 100.0) if projected_total > 0 else 0.0, 1)

    # Safe leave days: how many days student can miss and still be >= min_req
    safe = 0
    if min_req > 0 and cpd > 0:
        numerator = (attended * 100.0) - (min_req * tot_cls)
        denominator = min_req * cpd
        if numerator > 0:
            safe = max(0, math.floor(numerator / denominator))
    elif min_req == 0:
        safe = 999

    eligible = projected >= min_req

    # Recovery classes needed if below minimum
    recovery = 0
    if att_pct < min_req and min_req < 100.0:
        req_x = (min_req * tot_cls - 100.0 * attended) / (100.0 - min_req)
        recovery = max(0, math.ceil(req_x))
    elif att_pct < min_req and min_req >= 100.0:
        recovery = 999  # Impossible to reach 100% once a class has been missed

    return {
        "current": round(att_pct, 1),
        "projected": projected,
        "safe_leave_days": safe,
        "eligible": eligible,
        "recovery_classes": recovery,
        "attended": attended,
        "total": tot_cls,
        "min_required": round(min_req, 1),
        "leave_days": l_days,
        "classes_per_day": cpd,
    }

def explain_plain(r: dict) -> str:
    """Non-AI fallback explanation, written for a student."""
    status = "You are SAFE to go" if r["eligible"] else "You are AT RISK (Attendance alert)"
    min_str = f"{r.get('min_required', 75)}%"
    msg = (f"Current attendance: {r['current']}%. If you take {r['safe_leave_days']} or fewer "
           f"leave days, you stay above your {min_str} minimum requirement. ")
    if r.get("recovery_classes"):
        msg += f"You need to attend {r['recovery_classes']} consecutive classes to recover."
    return f"{status}. {msg}"
