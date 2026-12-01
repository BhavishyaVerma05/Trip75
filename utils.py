"""Shared helpers: security, validation, formatting."""
import hashlib, re
from datetime import datetime, date

def hash_password(password: str) -> str:
    """Hash a password with SHA-256 + salt so it can't be read back."""
    salt = "student_travel_app_"
    return hashlib.sha256((salt + password).encode()).hexdigest()

def valid_email(email: str) -> bool:
    """Basic email format check."""
    return bool(re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email))

def to_number(value, default=0.0):
    """Safely convert user input to float; return default on failure."""
    try:
        return float(str(value).replace(",", "").strip())
    except (ValueError, TypeError):
        return default

def parse_date(text: str) -> date | None:
    """Parse 'YYYY-MM-DD' from a Streamlit date input or string."""
    if isinstance(text, date):
        return text
    try:
        return datetime.strptime(str(text).strip(), "%Y-%m-%d").date()
    except ValueError:
        return None

def money(n) -> str:
    """Format a number as Indian rupees."""
    return f"₹{to_number(n):,.0f}"

def days_between(start, end) -> int:
    """Inclusive day count between two dates (both endpoints)."""
    s, e = parse_date(start), parse_date(end)
    return max(0, (e - s).days + 1) if s and e else 0