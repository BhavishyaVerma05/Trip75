"""
Trip75 — AI Student Travel Assistant & Squad Sync
Artistic Butter Video Design System: Vibrant Dark Dashboard Layout with Top-Nav
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

import database as db
import utils, attendance, budget, compatibility, distance, demo
import recommendation, expense, weather, safety, vote, itinerary, ai

try:
    st.set_page_config(
        page_title="Trip75 · College Travel Sync",
        page_icon="🎒",
        layout="wide",
        initial_sidebar_state="collapsed",
    )
except Exception:
    pass

# ─────────────────────────────────────────────────────────────────────────────
# ARTISTIC COLORFUL DARK THEME CSS
# ─────────────────────────────────────────────────────────────────────────────
THEME_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300;400;500;600;700&family=Syne:wght@500;700;800;900&display=swap');

/* ── Force Permanent Dark Canvas Across All Reruns ─────────── */
:root {
    color-scheme: dark !important;
}
html, body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"], [data-testid="stToolbar"] {
    background-color: #0A0A0E !important;
    color: #F3F4F6 !important;
    font-family: 'Space Grotesk', -apple-system, BlinkMacSystemFont, sans-serif !important;
}
section[data-testid="stSidebar"] { display: none !important; }
header[data-testid="stHeader"] { display: none !important; }
footer { display: none !important; }
#MainMenu { visibility: hidden !important; }

/* ── Container Padding ──────────────────────────────────────── */
.block-container {
    padding: 24px 36px 64px !important;
    max-width: 1440px !important;
    margin: 0 auto !important;
}

/* ── Custom Scrollbar ───────────────────────────────────────── */
::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: #0A0A0E; }
::-webkit-scrollbar-thumb { background: #262630; border-radius: 9999px; }
::-webkit-scrollbar-thumb:hover { background: #4DC5E5; }

/* ── Top Dashboard Glass Bar ────────────────────────────────── */
.trip-topbar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    background: linear-gradient(180deg, rgba(18, 18, 26, 0.85) 0%, rgba(12, 12, 18, 0.95) 100%);
    border: 1px solid rgba(255, 255, 255, 0.08);
    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.4), inset 0 1px 0 rgba(255, 255, 255, 0.08);
    backdrop-filter: blur(20px);
    border-radius: 20px;
    padding: 16px 28px;
    margin-bottom: 24px;
}
.trip-brand {
    font-family: 'Syne', sans-serif;
    font-size: 28px;
    font-weight: 800;
    color: #FFFFFF;
    letter-spacing: -0.03em;
    display: flex;
    align-items: center;
    gap: 8px;
}
.trip-brand-glow {
    background: linear-gradient(135deg, #4DC5E5 0%, #38BDF8 50%, #818CF8 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}
.trip-tagline {
    font-size: 13px;
    color: #9CA3AF;
    font-weight: 500;
    margin-left: 6px;
    letter-spacing: 0.02em;
}
.trip-user-pill {
    display: flex;
    align-items: center;
    gap: 12px;
    background: rgba(255, 255, 255, 0.04);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 9999px;
    padding: 6px 16px 6px 8px;
}
.trip-user-avatar {
    width: 32px;
    height: 32px;
    border-radius: 9999px;
    background: linear-gradient(135deg, #4DC5E5, #8B5CF6);
    color: #0A0A0E;
    font-weight: 800;
    font-size: 14px;
    display: flex;
    align-items: center;
    justify-content: center;
}

/* ── Top Dashboard Navigation (st.pills styling) ────────────── */
div[data-testid="stPills"] {
    background: rgba(18, 18, 26, 0.9) !important;
    border: 1px solid rgba(255, 255, 255, 0.08) !important;
    border-radius: 16px !important;
    padding: 6px 10px !important;
    gap: 4px !important;
    margin-bottom: 28px !important;
    display: flex !important;
    flex-wrap: wrap !important;
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.25) !important;
}
div[data-testid="stPills"] button {
    background: transparent !important;
    color: #9CA3AF !important;
    border: none !important;
    border-radius: 12px !important;
    font-family: 'Space Grotesk', sans-serif !important;
    font-size: 14px !important;
    font-weight: 500 !important;
    padding: 8px 18px !important;
    transition: all 0.2s cubic-bezier(0.16, 1, 0.3, 1) !important;
}
div[data-testid="stPills"] button:hover {
    color: #FFFFFF !important;
    background: rgba(255, 255, 255, 0.06) !important;
}
div[data-testid="stPills"] button[aria-selected="true"] {
    background: linear-gradient(135deg, #4DC5E5 0%, #0284C7 100%) !important;
    color: #0A0A0E !important;
    font-weight: 700 !important;
    box-shadow: 0 0 20px rgba(77, 197, 229, 0.45) !important;
}

/* ── Form Container Override ────────────────────────────────── */
div[data-testid="stForm"] {
    background: #111118 !important;
    border: 1px solid rgba(255, 255, 255, 0.08) !important;
    border-radius: 20px !important;
    padding: 28px !important;
    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.4) !important;
}

/* ── Artistic Headings ───────────────────────────────────────── */
.art-header-wrap {
    margin-bottom: 28px;
    position: relative;
}
.art-chip {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: rgba(77, 197, 229, 0.12);
    border: 1px solid rgba(77, 197, 229, 0.3);
    color: #4DC5E5;
    font-size: 12px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    padding: 6px 14px;
    border-radius: 9999px;
    margin-bottom: 12px;
}
.art-title {
    font-family: 'Syne', sans-serif;
    font-size: clamp(34px, 4.5vw, 54px);
    font-weight: 800;
    line-height: 1.1;
    letter-spacing: -0.03em;
    color: #FFFFFF;
    margin-bottom: 8px;
}
.art-title span.grad {
    background: linear-gradient(135deg, #4DC5E5 0%, #A855F7 50%, #EC4899 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}
.art-title span.grad-emerald {
    background: linear-gradient(135deg, #10B981 0%, #34D399 50%, #4DC5E5 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}
.art-subtitle {
    font-size: 16px;
    color: #9CA3AF;
    line-height: 1.6;
    max-width: 800px;
}

/* ── Colorful Stat Cards ────────────────────────────────────── */
.stat-card-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
    gap: 16px;
    margin-bottom: 28px;
}
.stat-box {
    background: #111118;
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 18px;
    padding: 24px;
    position: relative;
    overflow: hidden;
    transition: transform 0.2s ease, border-color 0.2s ease;
}
.stat-box:hover {
    transform: translateY(-2px);
    border-color: rgba(255, 255, 255, 0.16);
}
.stat-box::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 3px;
}
.stat-box.cyan::before    { background: linear-gradient(90deg, #4DC5E5, transparent); }
.stat-box.emerald::before { background: linear-gradient(90deg, #10B981, transparent); }
.stat-box.purple::before  { background: linear-gradient(90deg, #A855F7, transparent); }
.stat-box.amber::before   { background: linear-gradient(90deg, #F59E0B, transparent); }
.stat-box.rose::before    { background: linear-gradient(90deg, #EF4444, transparent); }

.stat-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 12px;
}
.stat-tag {
    font-size: 12px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.08em;
}
.stat-tag.cyan    { color: #4DC5E5; }
.stat-tag.emerald { color: #10B981; }
.stat-tag.purple  { color: #C084FC; }
.stat-tag.amber   { color: #FBBF24; }
.stat-tag.rose    { color: #F87171; }

.stat-num {
    font-family: 'Syne', sans-serif;
    font-size: 38px;
    font-weight: 800;
    color: #FFFFFF;
    line-height: 1;
    margin-bottom: 8px;
    letter-spacing: -0.02em;
}
.stat-desc {
    font-size: 13px;
    color: #9CA3AF;
    display: flex;
    align-items: center;
    gap: 6px;
}

/* ── Content Cards with Colorful Borders ────────────────────── */
.color-card {
    background: #111118;
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 20px;
    padding: 28px;
    margin-bottom: 22px;
    box-shadow: 0 8px 30px rgba(0, 0, 0, 0.35);
}
.color-card.purple-glow {
    background: linear-gradient(180deg, #161224 0%, #111118 100%);
    border: 1px solid rgba(168, 85, 247, 0.25);
    box-shadow: 0 10px 40px rgba(168, 85, 247, 0.12);
}
.color-card.cyan-glow {
    background: linear-gradient(180deg, #0E1822 0%, #111118 100%);
    border: 1px solid rgba(77, 197, 229, 0.25);
    box-shadow: 0 10px 40px rgba(77, 197, 229, 0.12);
}
.color-card.emerald-glow {
    background: linear-gradient(180deg, #0C1A16 0%, #111118 100%);
    border: 1px solid rgba(16, 185, 129, 0.25);
    box-shadow: 0 10px 40px rgba(16, 185, 129, 0.12);
}

/* ── Card Titles & Badges ───────────────────────────────────── */
.card-title {
    font-family: 'Syne', sans-serif;
    font-size: 24px;
    font-weight: 700;
    color: #FFFFFF;
    margin-bottom: 8px;
    letter-spacing: -0.02em;
}
.card-subtitle {
    font-size: 14px;
    color: #9CA3AF;
    margin-bottom: 20px;
}

/* ── Tag Chips ──────────────────────────────────────────────── */
.pill-tag {
    display: inline-flex;
    align-items: center;
    gap: 4px;
    padding: 5px 12px;
    border-radius: 9999px;
    font-size: 12px;
    font-weight: 600;
    margin-right: 6px;
    margin-bottom: 6px;
}
.pill-tag.cyan {
    background: rgba(77, 197, 229, 0.12);
    border: 1px solid rgba(77, 197, 229, 0.3);
    color: #4DC5E5;
}
.pill-tag.emerald {
    background: rgba(16, 185, 129, 0.12);
    border: 1px solid rgba(16, 185, 129, 0.3);
    color: #34D399;
}
.pill-tag.purple {
    background: rgba(168, 85, 247, 0.12);
    border: 1px solid rgba(168, 85, 247, 0.3);
    color: #C084FC;
}
.pill-tag.amber {
    background: rgba(245, 158, 11, 0.12);
    border: 1px solid rgba(245, 158, 11, 0.3);
    color: #FBBF24;
}
.pill-tag.rose {
    background: rgba(239, 68, 68, 0.12);
    border: 1px solid rgba(239, 68, 68, 0.3);
    color: #F87171;
}

/* ── Destination Rank Cards ─────────────────────────────────── */
.dest-card {
    background: #111118;
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 20px;
    padding: 24px 28px;
    margin-bottom: 16px;
    position: relative;
    overflow: hidden;
    transition: all 0.25s ease;
}
.dest-card:hover {
    transform: translateY(-3px);
    border-color: rgba(77, 197, 229, 0.4);
    box-shadow: 0 12px 40px rgba(0, 0, 0, 0.4);
}
.dest-badge-rank {
    position: absolute;
    top: 20px;
    right: 28px;
    font-family: 'Syne', sans-serif;
    font-size: 48px;
    font-weight: 900;
    color: rgba(255, 255, 255, 0.05);
    user-select: none;
}
.dest-header {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    margin-bottom: 10px;
}
.dest-name {
    font-family: 'Syne', sans-serif;
    font-size: 28px;
    font-weight: 800;
    color: #FFFFFF;
    letter-spacing: -0.02em;
}
.dest-state {
    font-size: 13px;
    color: #9CA3AF;
    font-weight: 500;
}
.dest-score {
    font-family: 'Syne', sans-serif;
    font-size: 24px;
    font-weight: 800;
    color: #4DC5E5;
    background: rgba(77, 197, 229, 0.1);
    border: 1px solid rgba(77, 197, 229, 0.25);
    border-radius: 9999px;
    padding: 4px 14px;
}
.dest-meta-row {
    display: flex;
    flex-wrap: wrap;
    gap: 20px;
    font-size: 14px;
    color: #D1D5DB;
    margin-top: 14px;
    padding-top: 14px;
    border-top: 1px solid rgba(255, 255, 255, 0.06);
}

/* ── Member Card ────────────────────────────────────────────── */
.member-chip-card {
    background: #14141E;
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 16px;
    padding: 20px;
    text-align: center;
}
.member-avatar {
    width: 48px;
    height: 48px;
    border-radius: 9999px;
    background: linear-gradient(135deg, #4DC5E5, #A855F7);
    color: #0A0A0E;
    font-weight: 800;
    font-size: 18px;
    display: flex;
    align-items: center;
    justify-content: center;
    margin: 0 auto 12px;
    box-shadow: 0 4px 16px rgba(77, 197, 229, 0.3);
}

/* ── Streamlit Element Overrides (Locked Dark) ───────────────── */
div.stButton > button {
    background: linear-gradient(135deg, #4DC5E5 0%, #0284C7 100%) !important;
    color: #0A0A0E !important;
    border: none !important;
    border-radius: 14px !important;
    font-family: 'Space Grotesk', sans-serif !important;
    font-size: 15px !important;
    font-weight: 700 !important;
    padding: 10px 24px !important;
    box-shadow: 0 4px 20px rgba(77, 197, 229, 0.3) !important;
    transition: all 0.2s ease !important;
}
div.stButton > button:hover {
    box-shadow: 0 6px 28px rgba(77, 197, 229, 0.5) !important;
    transform: translateY(-1px) !important;
    color: #000000 !important;
}

div.stFormSubmitButton > button {
    background: linear-gradient(135deg, #4DC5E5 0%, #0284C7 100%) !important;
    color: #0A0A0E !important;
    border: none !important;
    border-radius: 14px !important;
    font-family: 'Space Grotesk', sans-serif !important;
    font-size: 15px !important;
    font-weight: 700 !important;
    padding: 12px 28px !important;
    box-shadow: 0 4px 20px rgba(77, 197, 229, 0.3) !important;
}

/* Inputs locked dark */
input, textarea, select,
div[data-baseweb="input"] > div,
div[data-baseweb="base-input"] > input,
div[data-baseweb="textarea"] textarea,
div[data-baseweb="select"] > div:first-child {
    background-color: #14141E !important;
    border: 1px solid rgba(255, 255, 255, 0.12) !important;
    border-radius: 12px !important;
    color: #FFFFFF !important;
    font-family: 'Space Grotesk', sans-serif !important;
}
div[data-baseweb="input"]:focus-within > div,
div[data-baseweb="select"]:focus-within > div:first-child {
    border-color: #4DC5E5 !important;
    box-shadow: 0 0 0 1px #4DC5E5 !important;
}

/* Popover & Select Menu */
div[data-baseweb="popover"], div[data-baseweb="calendar"] {
    background-color: #14141E !important;
    color: #FFFFFF !important;
    border: 1px solid rgba(255, 255, 255, 0.12) !important;
    border-radius: 12px !important;
}
div[data-baseweb="calendar"] button {
    color: #FFFFFF !important;
}
div[data-baseweb="menu"], ul[data-baseweb="menu"] {
    background-color: #14141E !important;
    border: 1px solid rgba(255, 255, 255, 0.12) !important;
    border-radius: 12px !important;
}
li[data-baseweb="menu-item"] {
    color: #E5E7EB !important;
    background-color: #14141E !important;
}
li[data-baseweb="menu-item"]:hover, li[data-baseweb="menu-item"][aria-selected="true"] {
    background-color: rgba(77, 197, 229, 0.15) !important;
    color: #4DC5E5 !important;
}

/* Progress bar */
div.stProgress > div > div > div > div {
    background: linear-gradient(90deg, #4DC5E5 0%, #10B981 100%) !important;
    border-radius: 9999px !important;
}
div.stProgress > div > div {
    background: #1F1F2E !important;
    border-radius: 9999px !important;
}

/* Expanders */
div[data-testid="stExpander"] > details {
    background: #111118 !important;
    border: 1px solid rgba(255, 255, 255, 0.08) !important;
    border-radius: 16px !important;
    margin-bottom: 12px !important;
}
div[data-testid="stExpander"] > details > summary {
    color: #E5E7EB !important;
    font-family: 'Syne', sans-serif !important;
    font-size: 16px !important;
    font-weight: 600 !important;
    padding: 16px 20px !important;
}

/* Alerts */
div[data-testid="stAlert"] {
    background: #14141E !important;
    border: 1px solid rgba(255, 255, 255, 0.1) !important;
    border-radius: 14px !important;
    color: #E5E7EB !important;
}
</style>
"""

# ─────────────────────────────────────────────────────────────────────────────
# NAVIGATION MENU CONFIGURATION
# ─────────────────────────────────────────────────────────────────────────────
NAV_CONFIG = [
    ("⚡ Overview", "Dashboard"),
    ("🛡️ Attendance 75%", "Attendance"),
    ("👥 Squad Crew", "Group"),
    ("🧭 Destinations", "Recommend"),
    ("💰 Budget Planner", "Budget"),
    ("💸 Expense Splits", "Expenses"),
    ("🗓️ AI Itinerary", "Itinerary"),
    ("🗳️ Squad Vote", "Vote"),
    ("☀️ Weather & Safety", "Safety"),
    ("👤 My Profile", "Profile"),
]
NAV_LABELS = [label for label, _ in NAV_CONFIG]
NAV_MAP = {label: page for label, page in NAV_CONFIG}
PAGE_TO_LABEL = {page: label for label, page in NAV_CONFIG}

def get_current_nav_label():
    cur_page = st.session_state.get("nav", "Dashboard")
    return PAGE_TO_LABEL.get(cur_page, "⚡ Overview")

def set_nav_page(page_name):
    st.session_state["nav"] = page_name
    st.rerun()

# ─────────────────────────────────────────────────────────────────────────────
# AUTHENTICATION SCREEN (Full Page Dark Artistic Mode)
# ─────────────────────────────────────────────────────────────────────────────
def render_auth_view():
    st.markdown("""
    <div style="text-align: center; padding: 40px 20px 20px;">
        <div class="art-chip">🎒 AI STUDENT TRIP PLANNER</div>
        <div class="art-title">
            Sync Group Trips.<br><span class="grad">Dodge Low Attendance.</span>
        </div>
        <div class="art-subtitle" style="margin: 0 auto 36px; max-width: 620px;">
            Trip75 unifies college squads across mandatory attendance cutoffs, budgets, dietary preferences, and curated Indian travel spots.
        </div>
    </div>
    """, unsafe_allow_html=True)

    col_l, col_m, col_r = st.columns([1, 1.4, 1])
    with col_m:
        st.markdown('<div class="color-card purple-glow">', unsafe_allow_html=True)

        auth_mode = st.radio(
            "Account Access",
            ["✨ Sign In", "🚀 Create Account"],
            horizontal=True,
            label_visibility="collapsed",
        )

        if auth_mode == "🚀 Create Account":
            st.markdown('<div class="card-title" style="font-size:22px; margin-top:14px;">Join Trip75</div>', unsafe_allow_html=True)
            with st.form("signup_form"):
                u = st.text_input("Choose Username", placeholder="e.g. rahul_tech")
                e = st.text_input("College Email", placeholder="e.g. rahul@bits-pilani.ac.in")
                p = st.text_input("Password", type="password")
                p_confirm = st.text_input("Confirm Password", type="password")

                if st.form_submit_button("Create My Account →", use_container_width=True):
                    if not u.strip() or not p:
                        st.error("Username and password are required.")
                    elif p != p_confirm:
                        st.error("Passwords do not match.")
                    elif not utils.valid_email(e):
                        st.error("Please enter a valid college email address.")
                    else:
                        uid = db.signup(u.strip(), utils.hash_password(p), e.strip())
                        if uid:
                            st.session_state["user"] = {"id": uid, "username": u.strip(), "email": e.strip()}
                            st.session_state["nav"] = "Profile"
                            st.success("Account created successfully! Let's set up your profile.")
                            st.rerun()
                        else:
                            st.error("Username already taken. Please pick another.")
        else:
            st.markdown('<div class="card-title" style="font-size:22px; margin-top:14px;">Welcome Back</div>', unsafe_allow_html=True)
            with st.form("signin_form"):
                u = st.text_input("Username")
                p = st.text_input("Password", type="password")
                if st.form_submit_button("Sign In →", use_container_width=True):
                    user_row = db.login(u.strip(), utils.hash_password(p))
                    if user_row:
                        st.session_state["user"] = user_row
                        st.session_state["nav"] = "Dashboard"
                        st.rerun()
                    else:
                        st.error("Invalid username or password.")

        st.markdown('<hr style="border-color: rgba(255,255,255,0.08); margin: 20px 0;">', unsafe_allow_html=True)
        st.markdown("""
        <div style="text-align: center; margin-bottom: 10px;">
            <span class="pill-tag cyan">INSTANT PREVIEW</span>
            <div style="font-size: 13px; color: #9CA3AF;">Explore a pre-seeded 4-student multi-city squad with expenses, votes & AI trip plans.</div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("🚀 Launch Live Demo Squad", use_container_width=True, key="btn_launch_demo"):
            demo_user = demo.seed_demo()
            st.session_state["user"] = demo_user
            st.session_state["nav"] = "Dashboard"
            st.rerun()

        st.markdown('</div>', unsafe_allow_html=True)

    # Feature Highlights Grid
    st.markdown("""
    <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 16px; margin-top: 36px;">
        <div class="stat-box cyan">
            <div class="stat-header">
                <span class="stat-tag cyan">75% DEBAR SHIELD</span>
                <span style="font-size: 20px;">🛡️</span>
            </div>
            <div style="font-size: 18px; font-weight: 700; color: #FFFFFF; margin-bottom: 6px;">Attendance Analyzer</div>
            <div style="font-size: 13px; color: #9CA3AF; line-height: 1.5;">Calculates safe leave days so you never drop below college eligibility limits.</div>
        </div>
        <div class="stat-box purple">
            <div class="stat-header">
                <span class="stat-tag purple">SQUAD COMPATIBILITY</span>
                <span style="font-size: 20px;">👥</span>
            </div>
            <div style="font-size: 18px; font-weight: 700; color: #FFFFFF; margin-bottom: 6px;">Harmony Algorithm</div>
            <div style="font-size: 13px; color: #9CA3AF; line-height: 1.5;">Evaluates diet, budget spread, and interests so nobody gets excluded.</div>
        </div>
        <div class="stat-box emerald">
            <div class="stat-header">
                <span class="stat-tag emerald">ZERO DRAMA</span>
                <span style="font-size: 20px;">💸</span>
            </div>
            <div style="font-size: 18px; font-weight: 700; color: #FFFFFF; margin-bottom: 6px;">Smart Debt Settlement</div>
            <div style="font-size: 13px; color: #9CA3AF; line-height: 1.5;">Minimizes inter-student repayments into simple 1-to-1 UPI transfers.</div>
        </div>
        <div class="stat-box amber">
            <div class="stat-header">
                <span class="stat-tag amber">CURATED SPOTS</span>
                <span style="font-size: 20px;">🧭</span>
            </div>
            <div style="font-size: 18px; font-weight: 700; color: #FFFFFF; margin-bottom: 6px;">56+ Student Destinations</div>
            <div style="font-size: 13px; color: #9CA3AF; line-height: 1.5;">Popular hubs + quiet hidden gems, ranked with real city distances.</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
# TOP DASHBOARD BAR & NAVIGATION COMPONENT
# ─────────────────────────────────────────────────────────────────────────────
def _ai_cfg():
    """Return (use_ai: bool, api_key: str) from .env + toggle."""
    if "use_ai" not in st.session_state:
        st.session_state["use_ai"] = ai.has_api_key()
    return bool(st.session_state["use_ai"]), ""

def render_top_dashboard(user):
    uname = user.get("username", "Student")
    u_initial = uname[0].upper() if uname else "?"

    if "use_ai" not in st.session_state:
        st.session_state["use_ai"] = ai.has_api_key()

    # Top Brand and User Bar
    col_brand, col_ai, col_user = st.columns([2.4, 1.1, 1.2])
    with col_brand:
        st.markdown(f"""
        <div class="trip-brand">
            🎒 Trip<span class="trip-brand-glow">75</span>
            <span class="trip-tagline">· College Squad Travel Sync</span>
        </div>
        """, unsafe_allow_html=True)
    with col_ai:
        has_env_key = ai.has_api_key()
        ai_on = st.session_state["use_ai"] and has_env_key
        badge_txt = "🤖 Google AI: ON" if ai_on else "⚙️ Mode: Offline"
        with st.popover(badge_txt, use_container_width=True):
            use_ai_toggle = st.toggle(
                "Enable Google Gemini AI Mode",
                value=st.session_state["use_ai"],
                help="Switch between Google Gemini AI Agent and deterministic offline Python mode.",
            )
            st.session_state["use_ai"] = use_ai_toggle
            if has_env_key:
                st.success("GEMINI_API_KEY loaded automatically from .env")
            else:
                st.caption("Running in offline Python mode. Set GEMINI_API_KEY once in .env to auto-enable Google AI.")
    with col_user:
        c_space, c_btn = st.columns([1, 1.1])
        with c_space:
            st.markdown(f"""
            <div style="display: flex; align-items: center; justify-content: flex-end; gap: 8px; height: 100%;">
                <div class="trip-user-avatar">{u_initial}</div>
                <span style="font-weight: 600; font-size: 14px; color: #E5E7EB;">{uname}</span>
            </div>
            """, unsafe_allow_html=True)
        with c_btn:
            if st.button("Sign Out ➔", use_container_width=True):
                st.session_state.clear()
                st.rerun()

    # Clickable Pills Navigation Bar
    cur_label = get_current_nav_label()
    selected_label = st.pills(
        "Navigation",
        NAV_LABELS,
        default=cur_label,
        label_visibility="collapsed",
    )

    if selected_label and selected_label != cur_label:
        set_nav_page(NAV_MAP[selected_label])

# ─────────────────────────────────────────────────────────────────────────────
# PAGE: DASHBOARD (Overview)
# ─────────────────────────────────────────────────────────────────────────────
def page_dashboard(user, profile):
    name = profile.get("name") if profile else user.get("username")
    college = profile.get("college", "University") if profile else "University"

    st.markdown(f"""
    <div class="art-header-wrap">
        <div class="art-chip">⚡ COMMAND CENTER · {college}</div>
        <div class="art-title">Hey, {name.split()[0]}! Welcome to your <span class="grad">Squad Dashboard</span></div>
        <div class="art-subtitle">Track your attendance eligibility, active trip squad harmony, and live cost projections in real time.</div>
    </div>
    """, unsafe_allow_html=True)

    if not profile:
        st.markdown("""
        <div class="color-card cyan-glow" style="text-align: center; padding: 36px 20px;">
            <div style="font-size: 40px; margin-bottom: 8px;">📋</div>
            <div class="card-title">Complete Your Student Profile</div>
            <div class="card-subtitle">Add your current attendance %, budget, and dietary preferences to unlock accurate squad sync.</div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("⚡ Set Up Profile Now"):
            set_nav_page("Profile")
        return

    # Attendance Analysis
    curr_att = float(profile.get("attendance") or 78.0)
    min_att = float(profile.get("min_attendance") or 75.0)
    att_res = attendance.analyze(curr_att, 120, min_att, 4, 5)

    is_safe = att_res["eligible"]
    att_color = "emerald" if is_safe else "rose"
    status_text = "SAFE TO BUNK ✓" if is_safe else "DEBAR RISK ⚠"

    # Colorful 4-stat grid
    st.markdown(f"""
    <div class="stat-card-grid">
        <div class="stat-box emerald">
            <div class="stat-header">
                <span class="stat-tag emerald">CURRENT ATTENDANCE</span>
                <span style="font-size: 18px;">📊</span>
            </div>
            <div class="stat-num">{att_res['current']}%</div>
            <div class="stat-desc">
                <span class="pill-tag emerald">Min: {min_att}%</span>
                <span>{att_res['attended']}/{att_res['total']} classes attended</span>
            </div>
        </div>
        <div class="stat-box cyan">
            <div class="stat-header">
                <span class="stat-tag cyan">PROJECTED (4-DAY TRIP)</span>
                <span style="font-size: 18px;">✈️</span>
            </div>
            <div class="stat-num">{att_res['projected']}%</div>
            <div class="stat-desc">
                <span class="pill-tag {'emerald' if is_safe else 'rose'}">{status_text}</span>
                <span>after missing 20 lectures</span>
            </div>
        </div>
        <div class="stat-box purple">
            <div class="stat-header">
                <span class="stat-tag purple">SAFE LEAVE ALLOWANCE</span>
                <span style="font-size: 18px;">🛡️</span>
            </div>
            <div class="stat-num">{att_res['safe_leave_days']} Days</div>
            <div class="stat-desc">
                <span class="pill-tag purple">Debar Shield</span>
                <span>days you can safely miss</span>
            </div>
        </div>
        <div class="stat-box amber">
            <div class="stat-header">
                <span class="stat-tag amber">DAILY BUDGET TARGET</span>
                <span style="font-size: 18px;">💰</span>
            </div>
            <div class="stat-num">₹{int(profile.get('budget', 2000)):,}</div>
            <div class="stat-desc">
                <span class="pill-tag amber">Per Day</span>
                <span>₹{int(profile.get('budget', 2000)) * 4:,} for 4-day trip</span>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Active Squad Section
    groups = db.my_groups(user["id"])
    if not groups:
        st.markdown("""
        <div class="color-card purple-glow" style="text-align: center; padding: 40px 20px;">
            <div style="font-size: 42px; margin-bottom: 10px;">🎒</div>
            <div class="card-title">No Squad Active Yet</div>
            <div class="card-subtitle">Create a travel squad with your classmates or ask a friend to invite your username.</div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("🚀 Create Your First Trip Squad"):
            set_nav_page("Group")
        return

    active_gid = st.session_state.get("gid", groups[0]["id"])
    if active_gid not in [g["id"] for g in groups]:
        active_gid = groups[0]["id"]
    st.session_state["gid"] = active_gid

    active_g = next(g for g in groups if g["id"] == active_gid)
    members = db.group_members(active_gid)
    comp = compatibility.score_group([m[2] for m in members])
    est = budget.estimate(4, len(members))

    col_squad, col_comp = st.columns([1.6, 1])
    with col_squad:
        st.markdown(f"""
        <div class="color-card cyan-glow">
            <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 16px;">
                <div>
                    <span class="pill-tag cyan">ACTIVE SQUAD</span>
                    <div class="card-title" style="font-size: 32px; margin-top: 6px;">{active_g['name']}</div>
                </div>
                <span class="pill-tag purple">{len(members)} Members Enrolled</span>
            </div>
            <div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; margin: 20px 0;">
                <div>
                    <div style="font-size: 12px; color: #9CA3AF; text-transform: uppercase;">Squad Harmony</div>
                    <div style="font-family: 'Syne', sans-serif; font-size: 34px; font-weight: 800; color: #4DC5E5;">
                        {comp['happiness']}%
                    </div>
                </div>
                <div>
                    <div style="font-size: 12px; color: #9CA3AF; text-transform: uppercase;">Est. Total (4 Days)</div>
                    <div style="font-family: 'Syne', sans-serif; font-size: 30px; font-weight: 800; color: #FFFFFF;">
                        {utils.money(est['total'])}
                    </div>
                </div>
                <div>
                    <div style="font-size: 12px; color: #9CA3AF; text-transform: uppercase;">Per Person Share</div>
                    <div style="font-family: 'Syne', sans-serif; font-size: 30px; font-weight: 800; color: #10B981;">
                        {utils.money(est['per_person'])}
                    </div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        if len(groups) > 1:
            g_names = {g["id"]: g["name"] for g in groups}
            switched_gid = st.selectbox(
                "Switch Active Squad",
                list(g_names.keys()),
                index=list(g_names.keys()).index(active_gid),
                format_func=lambda x: f"🎒 {g_names[x]}",
                key="dash_squad_switch"
            )
            if switched_gid != active_gid:
                st.session_state["gid"] = switched_gid
                st.rerun()

        qa1, qa2, qa3 = st.columns(3)
        if qa1.button("🧭 Top Destinations", use_container_width=True):
            set_nav_page("Recommend")
        if qa2.button("💸 Expense Splitter", use_container_width=True):
            set_nav_page("Expenses")
        if qa3.button("🗳️ Cast Squad Vote", use_container_width=True):
            set_nav_page("Vote")

    with col_comp:
        st.markdown("""
        <div class="color-card purple-glow">
            <div class="card-title" style="font-size: 20px;">Vibe & Compatibility</div>
            <div class="card-subtitle">Alignment across squad preferences</div>
        """, unsafe_allow_html=True)

        for dim, score in comp["scores"].items():
            color_hex = "#4DC5E5" if score >= 80 else ("#F59E0B" if score >= 60 else "#EF4444")
            st.markdown(f"""
            <div style="margin-bottom: 10px;">
                <div style="display: flex; justify-content: space-between; font-size: 13px; margin-bottom: 4px;">
                    <span style="color: #D1D5DB;">{dim}</span>
                    <span style="color: {color_hex}; font-weight: 700;">{score}%</span>
                </div>
                <div style="height: 6px; background: rgba(255,255,255,0.06); border-radius: 999px; overflow: hidden;">
                    <div style="height: 100%; width: {score}%; background: {color_hex}; border-radius: 999px;"></div>
                </div>
            </div>
            """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
# PAGE: ATTENDANCE ANALYZER
# ─────────────────────────────────────────────────────────────────────────────
def page_attendance(user, profile):
    st.markdown("""
    <div class="art-header-wrap">
        <div class="art-chip">🛡️ 75% ATTENDANCE SHIELD</div>
        <div class="art-title">College <span class="grad-emerald">Attendance Feasibility</span></div>
        <div class="art-subtitle">Simulate trip leave days, test your college debar threshold, and get AI academic recovery guidance.</div>
    </div>
    """, unsafe_allow_html=True)

    p = profile or {}
    c1, c2, c3 = st.columns(3)
    att = c1.number_input("Current Attendance %", 0.0, 100.0, float(p.get("attendance") or 78.0), 0.5)
    tot = c2.number_input("Classes Held So Far This Term", 1, 500, 120)
    mn = c3.number_input("Minimum Required % (College Policy)", 0.0, 100.0, float(p.get("min_attendance") or 75.0), 0.5)

    c4, c5 = st.columns(2)
    leave = c4.number_input("Planned Leave Days for Trip", 0, 30, 4)
    cpd = c5.number_input("Average Classes Scheduled Per Day", 1, 12, 5)

    r = attendance.analyze(att, tot, mn, leave, cpd)
    is_safe = r["eligible"]

    st.markdown(f"""
    <div class="stat-card-grid" style="margin-top: 20px;">
        <div class="stat-box {'emerald' if r['current'] >= mn else 'rose'}">
            <div class="stat-header">
                <span class="stat-tag {'emerald' if r['current'] >= mn else 'rose'}">CURRENT ATTENDANCE</span>
                <span>📊</span>
            </div>
            <div class="stat-num">{r['current']}%</div>
            <div class="stat-desc">Attended {r['attended']} of {r['total']} classes</div>
        </div>
        <div class="stat-box {'emerald' if is_safe else 'rose'}">
            <div class="stat-header">
                <span class="stat-tag {'emerald' if is_safe else 'rose'}">PROJECTED ATTENDANCE</span>
                <span>📈</span>
            </div>
            <div class="stat-num">{r['projected']}%</div>
            <div class="stat-desc">
                <span class="pill-tag {'emerald' if is_safe else 'rose'}">{'SAFE ✓' if is_safe else 'DEBAR RISK ⚠'}</span>
                <span>Threshold: {mn}%</span>
            </div>
        </div>
        <div class="stat-box cyan">
            <div class="stat-header">
                <span class="stat-tag cyan">SAFE LEAVE DAYS</span>
                <span>🛡️</span>
            </div>
            <div class="stat-num">{r['safe_leave_days']} Days</div>
            <div class="stat-desc">Without breaching {mn}% cutoff</div>
        </div>
        <div class="stat-box amber">
            <div class="stat-header">
                <span class="stat-tag amber">RECOVERY CLASSES NEEDED</span>
                <span>🎓</span>
            </div>
            <div class="stat-num">{r['recovery_classes']}</div>
            <div class="stat-desc">{'Consecutive classes to recover' if r['recovery_classes'] else 'Zero recovery needed'}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.progress(min(1.0, r["projected"] / 100.0))

    st.markdown('<div class="color-card cyan-glow" style="margin-top: 24px;">', unsafe_allow_html=True)
    use_ai, api_key = _ai_cfg()
    mode_lbl = "🤖 Google AI Verdict" if (use_ai and ai.has_api_key(api_key)) else "📘 Offline Attendance Verdict"
    st.markdown(f'<div class="card-title" style="font-size: 20px;">{mode_lbl}</div>', unsafe_allow_html=True)
    ai_verdict = ai.explain_attendance(r, use_ai=use_ai, api_key=api_key)
    st.markdown(f'<div style="font-size: 15px; line-height: 1.7; color: #E5E7EB;">{ai_verdict}</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
# PAGE: SQUAD CREW & COMPATIBILITY
# ─────────────────────────────────────────────────────────────────────────────
def page_group(user, profile):
    st.markdown("""
    <div class="art-header-wrap">
        <div class="art-chip">👥 SQUAD COORDINATION</div>
        <div class="art-title">Group Roster & <span class="grad">Harmony Meter</span></div>
        <div class="art-subtitle">Manage group members, invite friends, and evaluate multidimensional compatibility.</div>
    </div>
    """, unsafe_allow_html=True)

    with st.expander("➕ Create a New Trip Squad", expanded=False):
        with st.form("create_squad_form"):
            g_name = st.text_input("Squad Name", placeholder="e.g. Manali Snow Expedition")
            if st.form_submit_button("Create Squad"):
                if g_name.strip():
                    new_gid = db.create_group(g_name.strip(), user["id"])
                    st.session_state["gid"] = new_gid
                    st.success(f"Squad '{g_name}' created!")
                    st.rerun()

    groups = db.my_groups(user["id"])
    if not groups:
        st.info("You are not part of any squads yet. Create one above.")
        return

    active_gid = st.session_state.get("gid", groups[0]["id"])
    g_names = {g["id"]: g["name"] for g in groups}
    chosen_gid = st.selectbox("Switch Active Squad", list(g_names.keys()), index=list(g_names.keys()).index(active_gid), format_func=lambda x: f"🎒 {g_names[x]}")
    st.session_state["gid"] = chosen_gid

    members = db.group_members(chosen_gid)

    st.markdown(f'<div class="card-title" style="font-size: 22px; margin: 24px 0 14px;">Squad Roster ({len(members)} Members)</div>', unsafe_allow_html=True)
    cols = st.columns(min(4, max(1, len(members))))
    for i, (m_uid, m_uname, m_prof) in enumerate(members):
        with cols[i % len(cols)]:
            att_v = m_prof.get("attendance")
            bud_v = m_prof.get("budget")
            st.markdown(f"""
            <div class="member-chip-card">
                <div class="member-avatar">{m_uname[0].upper()}</div>
                <div style="font-weight: 700; font-size: 16px; color: #FFFFFF;">{m_uname}</div>
                <div style="font-size: 13px; color: #9CA3AF; margin-bottom: 8px;">{m_prof.get('name') or 'Student'}</div>
                <div>
                    <span class="pill-tag cyan">Att: {att_v or '75'}%</span>
                    <span class="pill-tag amber">₹{int(bud_v or 2000):,}/d</span>
                </div>
            </div>
            """, unsafe_allow_html=True)

    with st.expander("🤝 Invite Friend by College Username"):
        with st.form("invite_friend_form"):
            inv_u = st.text_input("Their Registered Username")
            if st.form_submit_button("Add to Squad"):
                found = db.find_user_by_username(inv_u.strip())
                if found:
                    db.add_member(chosen_gid, found["id"])
                    st.success(f"Added @{inv_u} to the squad!")
                    st.rerun()
                else:
                    st.error("No student found with that username.")

    # Compatibility Breakdown
    comp = compatibility.score_group([m[2] for m in members])
    st.markdown('<hr style="border-color: rgba(255,255,255,0.08); margin: 30px 0;">', unsafe_allow_html=True)

    c_harm, c_bars = st.columns([1, 1.4])
    with c_harm:
        st.markdown(f"""
        <div class="color-card purple-glow" style="text-align: center; padding: 40px 24px;">
            <div class="art-chip">SQUAD HARMONY SCORE</div>
            <div style="font-family: 'Syne', sans-serif; font-size: 78px; font-weight: 900; color: #C084FC; line-height: 1; margin: 12px 0;">
                {comp['happiness']}%
            </div>
            <div style="font-size: 14px; color: #D1D5DB;">Calculated from budgets, dietary overlap, and attendance stability.</div>
        </div>
        """, unsafe_allow_html=True)

    with c_bars:
        st.markdown('<div class="color-card">', unsafe_allow_html=True)
        st.markdown('<div class="card-title" style="font-size: 20px;">Compatibility Breakdown</div>', unsafe_allow_html=True)
        for dim, score in comp["scores"].items():
            color_hex = "#10B981" if score >= 80 else ("#F59E0B" if score >= 60 else "#EF4444")
            st.markdown(f"""
            <div style="margin-bottom: 12px;">
                <div style="display: flex; justify-content: space-between; font-size: 14px; margin-bottom: 4px;">
                    <span style="font-weight: 600; color: #FFFFFF;">{dim}</span>
                    <span style="color: {color_hex}; font-weight: 700;">{score}%</span>
                </div>
                <div style="height: 8px; background: rgba(255,255,255,0.06); border-radius: 999px; overflow: hidden;">
                    <div style="height: 100%; width: {score}%; background: {color_hex}; border-radius: 999px;"></div>
                </div>
            </div>
            """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
# PAGE: DESTINATION RECOMMENDATIONS
# ─────────────────────────────────────────────────────────────────────────────
def _render_dest_card(t: dict, rank_label: str, scope_key: str, key_prefix: str, is_gem: bool = False):
    """Render a destination recommendation card with Plan, Vote, and Visited/Remove actions."""
    row = t["row"]
    tr = t.get("transit", {})
    reasons_html = "".join(
        f'<span class="pill-tag {"purple" if "Hidden Gem" in r else ("amber" if "Preferred" in r else "cyan")}">{r}</span>'
        for r in t["reasons"]
    )
    city_pills = "".join(
        f'<span class="pill-tag purple">{c["city"]}: {c["km"] or "?"} km (~{c["hours"]}h {c["mode"]} · ₹{c["round_trip_cost"]})</span>'
        for c in tr.get("per_city", [])
    )
    km_txt = f"{tr['avg_km']} km" if tr.get("avg_km") else "—"
    hub = row.get("nearest_hub", "Major Transit Hub")
    major_dist_str = " · ".join(
        f"{city}: {row.get(f'dist_{city.lower()}_km') or '—'} km"
        for city in ["Delhi", "Mumbai", "Bangalore", "Hyderabad", "Pune", "Kolkata"]
    )
    border_style = "border-color: rgba(168, 85, 247, 0.35);" if is_gem else ""
    gem_tag = '<span class="pill-tag purple">✨ HIDDEN GEM</span>' if is_gem else ""
    pref_tag = '<span class="pill-tag amber">⭐ PREFERRED</span>' if t.get("is_preferred") else ""

    st.markdown(f"""
    <div class="dest-card" style="{border_style}">
        <div class="dest-badge-rank">{rank_label}</div>
        <div class="dest-header">
            <div>
                <div class="dest-state">{row['state'].upper()} · HUB: {hub}</div>
                <div class="dest-name">{t['name']} {gem_tag} {pref_tag}</div>
            </div>
            <div class="dest-score">{t['score']}% MATCH</div>
        </div>
        <div style="margin: 10px 0;">{reasons_html}</div>
        <div style="margin: 6px 0;">{city_pills}</div>
        <div style="font-size: 12px; color: #9CA3AF; margin-top: 8px;">
            🗺️ <b>Distances from major cities:</b> {major_dist_str}
        </div>
        <div class="dest-meta-row">
            <div>📏 <b>{km_txt}</b> avg distance</div>
            <div>🚆 <b>{tr.get('recommended_mode', 'Train')}</b> (~{tr.get('avg_hours', row['travel_hours'])} hrs · ~{utils.money(tr.get('avg_round_trip_cost', 1500))} RT)</div>
            <div>💰 <b>{utils.money(row['budget_per_day'])}</b> / day</div>
            <div>🌤️ Weather: <b>{str(row['weather']).capitalize()}</b></div>
            <div>📅 Season: <b>{row['best_season']}</b></div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    c_a1, c_a2, c_a3 = st.columns([1, 1, 1])
    with c_a1:
        if st.button(f"🤖 Plan Trip", key=f"btn_itin_{key_prefix}", use_container_width=True):
            st.session_state["selected_dest_name"] = t["name"]
            set_nav_page("Itinerary")
    with c_a2:
        if st.button(f"🗳️ Vote", key=f"btn_vote_{key_prefix}", use_container_width=True):
            st.session_state["selected_dest_name"] = t["name"]
            set_nav_page("Vote")
    with c_a3:
        if st.button(f"✓ Visited · Remove", key=f"btn_visit_{key_prefix}", use_container_width=True):
            db.mark_visited(scope_key, t["name"])
            st.success(f"Marked '{t['name']}' as visited and removed from recommendations.")
            st.rerun()

def page_recommend(user, profile, gid):
    use_ai, api_key = _ai_cfg()
    scope_key = f"group:{gid}" if gid else f"user:{user['id']}"

    st.markdown("""
    <div class="art-header-wrap">
        <div class="art-chip">🧭 DISTANCE-AWARE DISCOVERY</div>
        <div class="art-title">Curated <span class="grad">Squad Destinations</span></div>
        <div class="art-subtitle">Top 6 squad matches + 2 quiet Hidden Gems (8 picks total), filtered by transit hours, distance, and visited history.</div>
    </div>
    """, unsafe_allow_html=True)

    members = db.group_members(gid) if gid else [(user["id"], user["username"], profile or {})]
    profs = [m[2] for m in members]
    squad_cities = [p.get("starting_city") for p in profs if p.get("starting_city")] or ["Bangalore"]

    c1, c2, c3, c4 = st.columns(4)
    avg_bud = int(sum(float(p.get("budget") or 2000) for p in profs) / max(1, len(profs)))
    cap = c1.slider("Max Budget / Day (₹)", 800, 5000, max(1500, avg_bud), 100)
    max_th = c2.slider("Max Transit Time (Hours)", 2, 40, 16, 1)
    t_mode = c3.selectbox("Transport Mode", distance.MODES, index=0)
    origin_override = c4.text_input("Starting City Override", ", ".join(dict.fromkeys(squad_cities)))
    origins = [c.strip() for c in origin_override.split(",") if c.strip()] or squad_cities

    season = st.selectbox("Preferred Season", ["Any Season", "Mar-Jun", "Oct-Mar", "Nov-Apr", "Sep-Mar"])

    # Add Destination + Manage Visited Places panels
    ai_connected = use_ai and ai.has_api_key(api_key)
    col_add, col_vis = st.columns(2)
    with col_add:
        with st.expander("➕ Add Destination & Preferred Location"):
            if ai_connected:
                st.caption("🤖 Google AI connected — only enter Place Name & State / Nearest Station; budget, weather, attractions & city distances are pulled automatically.")
                with st.form("add_dest_ai_form"):
                    new_name = st.text_input("Place Name", placeholder="e.g. Dandeli, Kalimpong, Matheran")
                    a1, a2 = st.columns(2)
                    new_state = a1.text_input("State (optional)", placeholder="e.g. Karnataka")
                    new_hub = a2.text_input("Nearest Station / Airport (optional)", placeholder="e.g. Hubballi Jn")
                    is_pref = st.checkbox("⭐ Suggest as Preferred Location", value=True)
                    if st.form_submit_button("🌐 Auto-Fetch & Save Destination →", use_container_width=True):
                        if not new_name.strip():
                            st.error("Please enter a Place Name.")
                        else:
                            with st.spinner(f"Fetching {new_name} info & distances via internet + Google AI..."):
                                details = ai.fetch_destination_details(
                                    new_name, new_state, new_hub,
                                    starting_city=origins[0] if origins else "Bangalore",
                                    api_key=api_key,
                                )
                                details["preferred"] = is_pref
                                ok, msg = recommendation.add_destination(details)
                            if ok:
                                st.success(msg)
                                st.rerun()
                            else:
                                st.error(msg)
            else:
                with st.form("add_dest_form"):
                    a1, a2 = st.columns(2)
                    new_name = a1.text_input("Destination Name", placeholder="e.g. Dandeli")
                    new_state = a2.text_input("State", placeholder="e.g. Karnataka")
                    a3, a4, a5 = st.columns(3)
                    new_bud = a3.number_input("Budget / Day (₹)", 500, 15000, 1500, 100)
                    new_hrs = a4.number_input("Travel Hours", 1, 48, 8, 1)
                    new_km = a5.number_input("Distance from your city (km)", 0, 4000, 0, 20)
                    new_hub = st.text_input("Nearest Station / Airport Hub", placeholder="e.g. Hubballi Jn")
                    a6, a7 = st.columns(2)
                    new_int = a6.text_input("Interests", "nature,adventure,photography")
                    new_season = a7.text_input("Best Season", "Oct-Mar")
                    a8, a9 = st.columns(2)
                    new_weather = a8.selectbox("Weather", ["sunny", "cold", "hot", "rainy"])
                    new_stay = a9.selectbox("Best Stay Style", ["dorm", "hostel", "hotel", "resort", "homestay"])
                    c_chk1, c_chk2 = st.columns(2)
                    is_pref = c_chk1.checkbox("⭐ Suggest as Preferred Location", value=True)
                    is_gem = c_chk2.checkbox("✨ Tag as Hidden Gem", value=True)

                    if st.form_submit_button("Save to Destinations CSV →", use_container_width=True):
                        ok, msg = recommendation.add_destination({
                            "name": new_name,
                            "state": new_state,
                            "budget_per_day": new_bud,
                            "travel_hours": new_hrs,
                            "distance_km": new_km if new_km > 0 else None,
                            "starting_city": origins[0] if origins else "",
                            "nearest_hub": new_hub,
                            "interests": new_int,
                            "best_season": new_season,
                            "weather": new_weather,
                            "accommodation": new_stay,
                            "preferred": is_pref,
                            "hidden_gem": is_gem,
                        })
                        if ok:
                            st.success(msg)
                            st.rerun()
                        else:
                            st.error(msg)

    visited = db.visited_list(scope_key)
    with col_vis:
        with st.expander(f"✅ Visited / Removed Places ({len(visited)})"):
            if not visited:
                st.caption("No destinations marked as visited yet. Click '✓ Visited · Remove' on any card to exclude it.")
            else:
                for v_name in visited:
                    vc1, vc2 = st.columns([3, 1.4])
                    vc1.markdown(f"<div style='padding:6px 0; color:#D1D5DB;'>✓ <b>{v_name}</b></div>", unsafe_allow_html=True)
                    if vc2.button("↩️ Restore", key=f"restore_{v_name}", use_container_width=True):
                        db.unmark_visited(scope_key, v_name)
                        st.rerun()

    interests = set()
    for p in profs:
        raw_int = str(p.get("interests", "beach,nature")).split(",")
        interests |= {w.strip().lower() for w in raw_int if w.strip()}

    group_prefs = {
        "interests": list(interests),
        "budget_cap": cap,
        "food": "any",
        "max_travel_hours": max_th,
        "season": "" if season == "Any Season" else season,
        "family": False,
        "starting_cities": origins,
        "transport_mode": t_mode,
    }

    ranked = recommendation.rank_with_gems(group_prefs, top_n=6, gem_n=2, exclude=visited)
    main_picks = ranked["main"]
    gem_picks = ranked["gems"]
    all_picks = ranked["all"]

    st.session_state["top"] = all_picks
    st.session_state["selected_transport_mode"] = t_mode

    if not all_picks:
        st.warning("All destinations are currently marked as visited! Restore one above to see recommendations.")
        return

    if not ranked["fits_transit"]:
        st.warning(f"No destinations are within {max_th} hrs from {', '.join(origins)} ({t_mode}) — showing the closest available destinations instead.")
        st.markdown(f'<div class="card-title" style="font-size: 22px; margin: 16px 0 14px;">Top {len(main_picks)} Closest Matches</div>', unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="card-title" style="font-size: 22px; margin: 20px 0 14px;">Top {len(main_picks)} Matches Within {max_th}h Transit</div>', unsafe_allow_html=True)

    for i, t in enumerate(main_picks, 1):
        _render_dest_card(t, f"0{i}", scope_key, f"main_{i}", is_gem=t.get("is_hidden_gem", False))

    if gem_picks:
        st.markdown('<hr style="border-color: rgba(255,255,255,0.08); margin: 28px 0;">', unsafe_allow_html=True)
        st.markdown(f'<div class="card-title" style="font-size: 22px; margin-bottom: 6px;">✨ {len(gem_picks)} Hidden Gem Picks (Peaceful & Less Crowded)</div>', unsafe_allow_html=True)
        st.markdown('<div style="font-size: 14px; color: #9CA3AF; margin-bottom: 16px;">Special offbeat destinations curated for squads who want scenic beauty without heavy tourist crowds.</div>', unsafe_allow_html=True)
        for j, g in enumerate(gem_picks, 1):
            _render_dest_card(g, f"💎{j}", scope_key, f"gem_{j}", is_gem=True)

    # Distance & AI Briefing Section (shows both AI or Offline clearly)
    top1 = all_picks[0]
    mode_tag = "Google Gemini AI Mode" if (use_ai and ai.has_api_key(api_key)) else "Offline Python Mode (No AI)"
    st.markdown(f'<div class="color-card purple-glow" style="margin-top: 24px;">', unsafe_allow_html=True)
    st.markdown(f'<div class="card-title" style="font-size: 20px;">🧭 Distance & Route Intelligence · <span style="color:#4DC5E5; font-size:15px;">{mode_tag}</span></div>', unsafe_allow_html=True)
    dist_text = ai.explain_distance(top1["transit"], top1["name"], cap, use_ai=use_ai, api_key=api_key)
    briefing = ai.explain_recommendation(all_picks, origins, use_ai=use_ai, api_key=api_key)
    st.markdown(f'<div style="font-size: 15px; line-height: 1.7; color: #FFFFFF; margin-bottom: 10px;"><b>Route & Distance ({top1["name"]}):</b> {dist_text}</div>', unsafe_allow_html=True)
    st.markdown(f'<div style="font-size: 15px; line-height: 1.7; color: #D1D5DB;"><b>Squad Fit Summary:</b> {briefing}</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    all_df = recommendation.load()
    with st.expander(f"🗺️ Browse All {len(all_df)} Destinations & Major-City Distances (km)"):
        show_cols = [
            "name", "state", "budget_per_day", "hidden_gem", "preferred", "nearest_hub",
            "dist_delhi_km", "dist_mumbai_km", "dist_bangalore_km",
            "dist_hyderabad_km", "dist_pune_km", "dist_chennai_km", "dist_kolkata_km",
        ]
        st.dataframe(all_df[show_cols], use_container_width=True, hide_index=True)

# ─────────────────────────────────────────────────────────────────────────────
# PAGE: BUDGET PLANNER
# ─────────────────────────────────────────────────────────────────────────────
def page_budget(user, profile, gid):
    st.markdown("""
    <div class="art-header-wrap">
        <div class="art-chip">💰 SMART FINANCE</div>
        <div class="art-title">Trip Cost & <span class="grad">Budget Planner</span></div>
        <div class="art-subtitle">Plan student transport, hostel stays, meals, and emergency buffers with live visual cost breakdown.</div>
    </div>
    """, unsafe_allow_html=True)

    members = db.group_members(gid) if gid else []
    default_ppl = max(1, len(members))

    c1, c2 = st.columns(2)
    days = c1.slider("Trip Duration (Days)", 1, 14, 4)
    people = c2.slider("Squad Size (People)", 1, 30, default_ppl)

    with st.expander("⚙️ Adjust Daily Rates (₹)", expanded=False):
        rates = dict(budget.DEFAULT_RATES)
        rc1, rc2 = st.columns(2)
        rates["transport"] = rc1.number_input("Transport / day", 0, 10000, rates["transport"], 100)
        rates["accommodation"] = rc2.number_input("Stay / day", 0, 10000, rates["accommodation"], 100)
        rates["food"] = rc1.number_input("Food / day", 0, 10000, rates["food"], 100)
        rates["activities"] = rc2.number_input("Activities / day", 0, 10000, rates["activities"], 100)
        rates["misc"] = rc1.number_input("Emergency buffer / day", 0, 10000, rates["misc"], 100)

    est = budget.estimate(days, people, rates)

    st.markdown(f"""
    <div class="stat-card-grid">
        <div class="stat-box cyan">
            <div class="stat-header"><span class="stat-tag cyan">GRAND TOTAL</span><span>💳</span></div>
            <div class="stat-num">{utils.money(est['total'])}</div>
            <div class="stat-desc">Entire squad aggregate</div>
        </div>
        <div class="stat-box emerald">
            <div class="stat-header"><span class="stat-tag emerald">PER PERSON SHARE</span><span>👤</span></div>
            <div class="stat-num">{utils.money(est['per_person'])}</div>
            <div class="stat-desc">All {days} days included</div>
        </div>
        <div class="stat-box amber">
            <div class="stat-header"><span class="stat-tag amber">DAILY HEAD COUNT</span><span>📅</span></div>
            <div class="stat-num">{utils.money(est['per_person'] // days)}</div>
            <div class="stat-desc">Per person per day</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Donut Chart with rich custom styling
    cats = est["categories"]
    fig = px.pie(
        names=[k.capitalize() for k in cats.keys()],
        values=list(cats.values()),
        hole=0.6,
        color_discrete_sequence=["#4DC5E5", "#10B981", "#8B5CF6", "#F59E0B", "#EC4899"],
    )
    fig.update_layout(
        paper_bgcolor="#111118",
        plot_bgcolor="#111118",
        font=dict(family="Space Grotesk, sans-serif", color="#FFFFFF", size=14),
        legend=dict(orientation="h", yanchor="bottom", y=-0.2, xanchor="center", x=0.5),
        margin=dict(l=20, r=20, t=20, b=40),
    )
    st.plotly_chart(fig, use_container_width=True)

# ─────────────────────────────────────────────────────────────────────────────
# PAGE: EXPENSE SPLITTER
# ─────────────────────────────────────────────────────────────────────────────
def page_expenses(user, profile, gid):
    st.markdown("""
    <div class="art-header-wrap">
        <div class="art-chip">💸 ZERO AWKWARDNESS</div>
        <div class="art-title">Fair Squad <span class="grad">Expense Splitter</span></div>
        <div class="art-subtitle">Log shared bills, handle multi-person splits, and calculate minimal settlement transfers.</div>
    </div>
    """, unsafe_allow_html=True)

    if not gid:
        st.info("Select or create a squad first in the Squad Crew page.")
        return

    members = db.group_members(gid)
    if not members:
        st.info("No members in squad yet.")
        return

    names = {m[0]: m[1] for m in members}
    uids = list(names.keys())

    with st.expander("➕ Log a New Group Expense", expanded=True):
        with st.form("new_expense_form"):
            c1, c2, c3 = st.columns(3)
            desc = c1.text_input("Description", placeholder="e.g. Train Tickets or Beach Resort")
            amt = c2.number_input("Amount (₹)", 1, 1000000, 3000, 100)
            payer_uid = c3.selectbox("Paid By", uids, format_func=lambda u: names[u])

            split = st.radio("Split Method", ["equal", "percent", "custom"], horizontal=True)
            split_data = {}
            if split in ("percent", "custom"):
                cols = st.columns(min(4, len(members)))
                for idx, (m_uid, m_uname, _) in enumerate(members):
                    split_data[str(m_uid)] = cols[idx % len(cols)].number_input(
                        f"{m_uname} ({'%' if split=='percent' else 'Shares'})",
                        0, 100, 100 // len(members) if split == 'percent' else 1
                    )

            if st.form_submit_button("Record Expense →"):
                db.add_expense(gid, desc, amt, payer_uid, split, split_data)
                st.success("Expense logged!")
                st.rerun()

    exps, pays = db.expenses_of(gid)
    bal = expense.compute_balances(exps, pays, uids, names)

    st.markdown(f'<div class="card-title" style="font-size: 22px; margin: 24px 0 14px;">Squad Balance Sheet ({len(exps)} Expenses Logged)</div>', unsafe_allow_html=True)
    b_cols = st.columns(min(4, max(1, len(members))))
    for idx, (uid, b_val) in enumerate(bal.items()):
        col = b_cols[idx % len(b_cols)]
        with col:
            if b_val > 0.01:
                st.markdown(f"""
                <div class="stat-box rose">
                    <div style="font-weight: 700; font-size: 16px; color: #FFFFFF;">{names.get(uid)}</div>
                    <div style="font-family: 'Syne', sans-serif; font-size: 24px; font-weight: 800; color: #EF4444; margin-top: 6px;">
                        Owes ₹{b_val:.2f}
                    </div>
                </div>
                """, unsafe_allow_html=True)
            elif b_val < -0.01:
                st.markdown(f"""
                <div class="stat-box emerald">
                    <div style="font-weight: 700; font-size: 16px; color: #FFFFFF;">{names.get(uid)}</div>
                    <div style="font-family: 'Syne', sans-serif; font-size: 24px; font-weight: 800; color: #10B981; margin-top: 6px;">
                        Is Owed ₹{abs(b_val):.2f}
                    </div>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div class="stat-box cyan">
                    <div style="font-weight: 700; font-size: 16px; color: #FFFFFF;">{names.get(uid)}</div>
                    <div style="font-family: 'Syne', sans-serif; font-size: 22px; font-weight: 800; color: #4DC5E5; margin-top: 6px;">
                        Settled ✓
                    </div>
                </div>
                """, unsafe_allow_html=True)

    settlements = expense.get_settlements(bal, names)
    if settlements:
        st.markdown('<div class="card-title" style="font-size: 22px; margin: 28px 0 12px;">Recommended Direct Settlements</div>', unsafe_allow_html=True)
        for s in settlements:
            st.markdown(f"""
            <div style="display: flex; justify-content: space-between; align-items: center; background: #14141E; border: 1px solid rgba(255,255,255,0.08); border-radius: 14px; padding: 16px 24px; margin-bottom: 10px;">
                <div style="font-size: 16px; color: #E5E7EB;">
                    <b style="color: #FFFFFF;">{s['from']}</b> ➔ <b style="color: #4DC5E5;">{s['to']}</b>
                </div>
                <div style="font-family: 'Syne', sans-serif; font-size: 24px; font-weight: 800; color: #10B981;">
                    ₹{s['amount']:.2f}
                </div>
            </div>
            """, unsafe_allow_html=True)

    with st.expander("💸 Record a Direct Repayment"):
        if not exps:
            st.info("No expenses logged yet.")
        else:
            with st.form("pay_repay_form"):
                e_obj = st.selectbox("Toward Expense", exps, format_func=lambda e: f"#{e['id']}: {e['description']} (₹{e['amount']})")
                p_user = st.selectbox("Who Paid", uids, format_func=lambda u: names[u])
                p_amt = st.number_input("Amount Paid (₹)", 1, 1000000, 1000)
                if st.form_submit_button("Record Payment"):
                    db.add_payment(e_obj["id"], p_user, p_amt)
                    st.success("Payment recorded!")
                    st.rerun()

# ─────────────────────────────────────────────────────────────────────────────
# PAGE: AI ITINERARY
# ─────────────────────────────────────────────────────────────────────────────
def page_itinerary(user, profile, gid, top):
    use_ai, api_key = _ai_cfg()
    st.markdown("""
    <div class="art-header-wrap">
        <div class="art-chip">🤖 GOOGLE AI TRIP PLANNER AGENT</div>
        <div class="art-title">Realistic <span class="grad">Full Trip Planner</span></div>
        <div class="art-subtitle">End-to-end itinerary tailored to your squad's starting cities, travel mode, budget, food rules, and stay style.</div>
    </div>
    """, unsafe_allow_html=True)

    members = db.group_members(gid) if gid else [(user["id"], user["username"], profile or {})]
    profs = [m[2] for m in members]
    squad_cities = [p.get("starting_city") or "Bangalore" for p in profs]
    avg_bud = int(sum(float(p.get("budget") or 2000) for p in profs) / max(1, len(profs)))

    if not top:
        top = recommendation.rank({
            "interests": ["beach", "nature"],
            "budget_cap": avg_bud,
            "starting_cities": squad_cities,
        }, 5)
        st.session_state["top"] = top

    # Squad context strip
    squad_pills = "".join(
        f'<span class="pill-tag cyan">{m[2].get("name") or m[1]} · {m[2].get("starting_city") or "Bangalore"} · ₹{int(m[2].get("budget") or 2000)}/d · {m[2].get("food") or "any"}</span>'
        for m in members
    )
    st.markdown(f"""
    <div class="color-card" style="padding: 18px 22px; margin-bottom: 18px;">
        <div style="font-size: 12px; color: #4DC5E5; text-transform: uppercase; font-weight: 700; margin-bottom: 8px;">
            SQUAD CONTEXT LOADED INTO PLANNER ({len(members)} STUDENTS)
        </div>
        <div>{squad_pills}</div>
    </div>
    """, unsafe_allow_html=True)

    # Planner controls
    all_dests_df = recommendation.load()
    all_names = list(all_dests_df["name"])
    rec_names = [t["name"] for t in top]
    ordered_names = rec_names + [n for n in all_names if n not in rec_names]

    default_idx = 0
    if "selected_dest_name" in st.session_state and st.session_state["selected_dest_name"] in ordered_names:
        default_idx = ordered_names.index(st.session_state["selected_dest_name"])

    c1, c2, c3, c4 = st.columns(4)
    dest_name = c1.selectbox("Destination", ordered_names, index=default_idx)
    days = c2.slider("Trip Duration (Days)", 2, 7, 4)
    default_mode = st.session_state.get("selected_transport_mode", "Auto")
    mode_idx = distance.MODES.index(default_mode) if default_mode in distance.MODES else 0
    t_mode = c3.selectbox("Mode of Transport", distance.MODES, index=mode_idx)
    stay_opts = ["hostel", "dorm", "hotel", "resort", "homestay"]
    stay_pref = c4.selectbox("Stay Style", stay_opts, index=0)

    user_notes = st.text_input(
        "Custom Group Notes for the AI Agent (optional)",
        placeholder="e.g. Celebrating end-sem exams, need pure-veg dinner options, sunrise viewpoints, scooter rentals",
    )

    dest_row = all_dests_df[all_dests_df["name"] == dest_name].iloc[0].to_dict()
    plan_key = f"{gid}_{dest_name}_{days}_{t_mode}_{stay_pref}_{use_ai}_{user_notes}"

    col_gen, col_mode = st.columns([2, 1])
    trigger_gen = col_gen.button("✨ Generate / Refresh Realistic Trip Plan", use_container_width=True)
    with col_mode:
        st.markdown(
            f'<div style="padding:10px 14px; border-radius:12px; background:#14141E; border:1px solid rgba(255,255,255,0.08); text-align:center; font-size:13px; color:#9CA3AF;">'
            f'Engine: <b style="color:#4DC5E5;">{"Google Gemini AI" if (use_ai and ai.has_api_key(api_key)) else "Offline Python"}</b></div>',
            unsafe_allow_html=True,
        )

    if trigger_gen or st.session_state.get("cached_plan_key") != plan_key:
        with st.spinner("Planning realistic route, hotels, and day-wise schedule..."):
            plan = ai.plan_full_trip(
                members=members,
                dest=dest_row,
                days=days,
                transport_mode=t_mode,
                stay_pref=stay_pref,
                user_notes=user_notes,
                use_ai=use_ai,
                api_key=api_key,
            )
            st.session_state["cached_plan"] = plan
            st.session_state["cached_plan_key"] = plan_key
    else:
        plan = st.session_state["cached_plan"]

    tr = plan["transit_plan"]
    km_txt = f"{tr['avg_km']} km" if tr.get("avg_km") else "—"

    # 1. Executive Summary + Cost Stats
    st.markdown(f"""
    <div class="color-card purple-glow" style="margin-top: 16px;">
        <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px; margin-bottom:10px;">
            <span class="pill-tag purple">🤖 {plan['mode_used']}</span>
            <span class="pill-tag emerald">Est. Total: {utils.money(plan['total_per_person'])} / person (incl. {tr['recommended_mode']})</span>
        </div>
        <div style="font-size: 16px; line-height: 1.7; color: #F3F4F6;">{plan['summary']}</div>
    </div>
    """, unsafe_allow_html=True)

    # 2. Distance & Transport Logistics
    city_cards_html = "".join(
        f'<span class="pill-tag cyan">{c["city"]} ➔ {dest_name}: {c["km"] or "?"} km · ~{c["hours"]}h via {c["mode"]} · ~{utils.money(c["round_trip_cost"])} RT</span>'
        for c in tr.get("per_city", [])
    )
    st.markdown(f"""
    <div class="color-card cyan-glow">
        <div class="card-title" style="font-size: 20px;">🚆 Distance & Transit Plan ({tr['recommended_mode']} · {km_txt})</div>
        <div style="margin: 10px 0;">{city_cards_html}</div>
        <div style="font-size: 14px; line-height: 1.7; color: #D1D5DB; margin-top: 8px;">{plan.get('transit_advice', '')}</div>
    </div>
    """, unsafe_allow_html=True)

    # 3. Hotel & Hostel Recommendations
    st.markdown('<div class="card-title" style="font-size: 22px; margin: 20px 0 12px;">🏨 Recommended Stays for Your Squad</div>', unsafe_allow_html=True)
    hotels = plan.get("hotels", [])
    h_cols = st.columns(max(1, min(3, len(hotels))))
    for idx, h in enumerate(hotels):
        with h_cols[idx % len(h_cols)]:
            st.markdown(f"""
            <div class="stat-box emerald" style="height: 100%;">
                <div class="stat-header">
                    <span class="stat-tag emerald">{h.get('type', 'Stay')}</span>
                    <span style="font-size: 16px;">🏨</span>
                </div>
                <div style="font-family: 'Syne', sans-serif; font-size: 19px; font-weight: 700; color: #FFFFFF; margin-bottom: 6px;">
                    {h.get('name', 'Student Stay')}
                </div>
                <div style="font-size: 13px; color: #4DC5E5; font-weight: 600; margin-bottom: 8px;">
                    {h.get('price_per_night', '₹900/night')} · 📍 {h.get('area', 'Central')}
                </div>
                <div style="font-size: 13px; color: #9CA3AF; line-height: 1.5;">
                    {h.get('why', '')}
                </div>
            </div>
            """, unsafe_allow_html=True)

    # 4. Day-by-Day Realistic Schedule
    st.markdown(f'<div class="card-title" style="font-size: 22px; margin: 24px 0 14px;">🗓️ Realistic Day-by-Day Itinerary ({days} Days)</div>', unsafe_allow_html=True)
    for d in plan["days"]:
        with st.expander(f"📍 Day {d['day']} · Est. Spend: {utils.money(d.get('budget', dest_row['budget_per_day']))} / person", expanded=(d['day'] == 1)):
            for slot, act in d["plan"].items():
                st.markdown(f"""
                <div style="display: flex; padding: 10px 0; border-bottom: 1px solid rgba(255,255,255,0.06);">
                    <div style="width: 120px; font-weight: 700; color: #4DC5E5; text-transform: uppercase; font-size: 13px;">{slot}</div>
                    <div style="color: #E5E7EB; font-size: 15px;">{act}</div>
                </div>
                """, unsafe_allow_html=True)

    # 5. Packing & Cost Summary
    c_pack, c_cost = st.columns(2)
    with c_pack:
        st.markdown('<div class="color-card" style="margin-top: 16px;">', unsafe_allow_html=True)
        st.markdown('<div class="card-title" style="font-size: 20px;">🎒 Tailored Packing Checklist</div>', unsafe_allow_html=True)
        for item in plan.get("packing", []):
            st.markdown(f'<div style="font-size: 14px; color: #9CA3AF; padding: 6px 0; border-bottom: 1px solid rgba(255,255,255,0.06);">✓ {item}</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
    with c_cost:
        st.markdown(f"""
        <div class="color-card emerald-glow" style="margin-top: 16px;">
            <div class="card-title" style="font-size: 20px;">💳 Trip Cost Breakdown</div>
            <div style="font-size: 14px; color: #9CA3AF; margin-bottom: 16px;">Combined stay, food, activities, and {tr['recommended_mode']} transit</div>
            <div style="display:flex; justify-content:space-between; padding:8px 0; border-bottom:1px solid rgba(255,255,255,0.06);">
                <span>On-Ground ({days}d × {utils.money(plan['per_day_per_person'])})</span>
                <b>{utils.money(plan['per_day_per_person'] * days)} / person</b>
            </div>
            <div style="display:flex; justify-content:space-between; padding:8px 0; border-bottom:1px solid rgba(255,255,255,0.06);">
                <span>Round-Trip {tr['recommended_mode']}</span>
                <b>{utils.money(plan['transit_per_person'])} / person</b>
            </div>
            <div style="display:flex; justify-content:space-between; padding:12px 0; font-size:18px; color:#10B981;">
                <b>Squad Grand Total ({len(members)} students)</b>
                <b>{utils.money(plan['total_budget'])}</b>
            </div>
        </div>
        """, unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
# PAGE: SQUAD VOTE
# ─────────────────────────────────────────────────────────────────────────────
def page_vote(user, profile, gid, top):
    st.markdown("""
    <div class="art-header-wrap">
        <div class="art-chip">🗳️ DEMOCRATIC CONSENSUS</div>
        <div class="art-title">Squad <span class="grad">Destination Vote</span></div>
        <div class="art-subtitle">One member, one vote. Settle destination debates fairly with live voting tallies.</div>
    </div>
    """, unsafe_allow_html=True)

    if not gid:
        st.info("Select or create a squad first.")
        return

    if not top:
        top = recommendation.rank({"interests": ["beach", "mountains"], "budget_cap": 2500}, 5)
        st.session_state["top"] = top

    options = [t["name"] for t in top]
    default_vote_idx = 0
    if "selected_dest_name" in st.session_state and st.session_state["selected_dest_name"] in options:
        default_vote_idx = options.index(st.session_state["selected_dest_name"])

    c1, c2 = st.columns([3, 1])
    choice = c1.selectbox("Select Your Vote", options, index=default_vote_idx)
    if c2.button("Cast Vote 🗳️", use_container_width=True):
        vote.cast(gid, user["id"], choice)
        st.success(f"Voted for {choice}!")
        st.rerun()

    results = vote.tally(gid)
    if results:
        df_v = pd.DataFrame(results)
        winner = df_v.iloc[0]

        st.markdown(f"""
        <div class="color-card cyan-glow" style="text-align: center; padding: 36px 20px; margin: 20px 0;">
            <div class="art-chip">LEADING PICK</div>
            <div style="font-family: 'Syne', sans-serif; font-size: 56px; font-weight: 900; color: #4DC5E5; margin: 8px 0;">
                {winner['destination']}
            </div>
            <div style="font-size: 16px; color: #D1D5DB;">{winner['n']} votes in the lead</div>
        </div>
        """, unsafe_allow_html=True)

        fig = px.bar(
            df_v,
            x="destination",
            y="n",
            labels={"destination": "Destination", "n": "Votes"},
            color="n",
            color_continuous_scale=[[0, "#1E1E2E"], [0.5, "#0284C7"], [1, "#4DC5E5"]],
        )
        fig.update_layout(
            paper_bgcolor="#111118",
            plot_bgcolor="#111118",
            font=dict(family="Space Grotesk, sans-serif", color="#FFFFFF"),
            yaxis=dict(tick0=0, dtick=1, gridcolor="#222230"),
            coloraxis_showscale=False,
            margin=dict(l=20, r=20, t=20, b=20),
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No votes cast yet. Be the first to vote!")

# ─────────────────────────────────────────────────────────────────────────────
# PAGE: WEATHER & SAFETY
# ─────────────────────────────────────────────────────────────────────────────
def page_safety(user, profile, gid, top):
    st.markdown("""
    <div class="art-header-wrap">
        <div class="art-chip">☀️ WEATHER & SAFETY</div>
        <div class="art-title">Climate & <span class="grad">Student Safety Protocol</span></div>
        <div class="art-subtitle">Simulated destination temperatures, weather activity suggestions, and national emergency contacts.</div>
    </div>
    """, unsafe_allow_html=True)

    if not top:
        top = recommendation.rank({"interests": ["beach"], "budget_cap": 2500}, 5)
        st.session_state["top"] = top

    dest_name = st.selectbox("Inspect Destination", [t["name"] for t in top])
    w = weather.get_weather(dest_name)
    acts = weather.suggest_activities(dest_name)

    st.markdown(f"""
    <div class="stat-card-grid">
        <div class="stat-box cyan">
            <div class="stat-header"><span class="stat-tag cyan">DESTINATION</span><span>📍</span></div>
            <div class="stat-num" style="font-size: 32px;">{dest_name}</div>
            <div class="stat-desc">Target squad location</div>
        </div>
        <div class="stat-box amber">
            <div class="stat-header"><span class="stat-tag amber">SIMULATED TEMPERATURE</span><span>🌡️</span></div>
            <div class="stat-num">{w['temp_c']}°C</div>
            <div class="stat-desc">Seasonal average</div>
        </div>
        <div class="stat-box emerald">
            <div class="stat-header"><span class="stat-tag emerald">CLIMATE CONDITION</span><span>🌤️</span></div>
            <div class="stat-num" style="font-size: 30px;">{w['condition'].capitalize()}</div>
            <div class="stat-desc">Ideal for excursions</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="card-title" style="font-size: 20px; margin: 16px 0 10px;">Suggested Activities</div>', unsafe_allow_html=True)
    for a in acts:
        st.markdown(f'<span class="pill-tag cyan">✓ {a}</span>', unsafe_allow_html=True)

    st.markdown('<hr style="border-color: rgba(255,255,255,0.08); margin: 30px 0;">', unsafe_allow_html=True)
    st.markdown('<div class="card-title" style="font-size: 22px; margin-bottom: 14px;">National Emergency Helplines</div>', unsafe_allow_html=True)
    e_cols = st.columns(len(safety.EMERGENCY))
    for idx, (svc, num) in enumerate(safety.EMERGENCY.items()):
        with e_cols[idx]:
            st.markdown(f"""
            <div class="stat-box rose" style="text-align: center; padding: 18px 10px;">
                <div style="font-size: 11px; color: #F87171; text-transform: uppercase; font-weight: 700;">{svc}</div>
                <div style="font-family: 'Syne', sans-serif; font-size: 28px; font-weight: 800; color: #FFFFFF; margin-top: 4px;">{num}</div>
            </div>
            """, unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
# PAGE: USER PROFILE (Artistic Step-by-Step Form)
# ─────────────────────────────────────────────────────────────────────────────
def page_profile(user, profile):
    st.markdown("""
    <div class="art-header-wrap">
        <div class="art-chip">👤 STUDENT PREFERENCES</div>
        <div class="art-title">My Travel <span class="grad">Profile & Rules</span></div>
        <div class="art-subtitle">Configure your attendance limits, daily budget, and dietary preferences to synchronize with your squad.</div>
    </div>
    """, unsafe_allow_html=True)

    p = profile or {}
    with st.form("edit_profile_form"):
        st.markdown("""
        <div style="display: flex; gap: 8px; margin-bottom: 16px;">
            <span class="pill-tag cyan">STEP 1</span>
            <span style="font-weight: 700; font-size: 18px; color: #FFFFFF;">Student Identity & Campus</span>
        </div>
        """, unsafe_allow_html=True)
        c1, c2 = st.columns(2)
        name = c1.text_input("Full Name", p.get("name", ""))
        college = c2.text_input("College / University Name", p.get("college", ""))

        st.markdown('<hr style="border-color: rgba(255,255,255,0.06); margin: 24px 0;">', unsafe_allow_html=True)
        st.markdown("""
        <div style="display: flex; gap: 8px; margin-bottom: 16px;">
            <span class="pill-tag emerald">STEP 2</span>
            <span style="font-weight: 700; font-size: 18px; color: #FFFFFF;">Academic Attendance & Daily Budget</span>
        </div>
        """, unsafe_allow_html=True)
        c3, c4, c5 = st.columns(3)
        att = c3.number_input("Current Attendance %", 0.0, 100.0, float(p.get("attendance") or 78.0), 0.5)
        mn = c4.number_input("College Minimum Cutoff %", 0.0, 100.0, float(p.get("min_attendance") or 75.0), 0.5)
        bud = c5.number_input("Daily Travel Budget (₹/day)", 0, 50000, int(p.get("budget") or 2000), 100)

        st.markdown('<hr style="border-color: rgba(255,255,255,0.06); margin: 24px 0;">', unsafe_allow_html=True)
        st.markdown("""
        <div style="display: flex; gap: 8px; margin-bottom: 16px;">
            <span class="pill-tag purple">STEP 3</span>
            <span style="font-weight: 700; font-size: 18px; color: #FFFFFF;">Dining, Stay & Travel Interests</span>
        </div>
        """, unsafe_allow_html=True)
        food_opts = ["veg", "non-veg", "eggetarian", "any"]
        acc_opts = ["dorm", "hostel", "hotel", "resort", "homestay"]
        c6, c7 = st.columns(2)
        curr_food = p.get("food", "veg") if p.get("food") in food_opts else "veg"
        curr_acc = p.get("accommodation", "dorm") if p.get("accommodation") in acc_opts else "dorm"
        food = c6.selectbox("Dietary Preference", food_opts, index=food_opts.index(curr_food))
        acc = c7.selectbox("Preferred Accommodation Style", acc_opts, index=acc_opts.index(curr_acc))

        interests = st.text_input("Vibe & Interests (comma-separated)", p.get("interests", "beach, nature, photography"))
        city = st.text_input("Campus City / Starting Hub", p.get("starting_city", ""))
        emg = st.text_input("Emergency Contact (Name & Phone Number)", p.get("emergency_contact", ""))

        st.markdown('<div style="height: 16px;"></div>', unsafe_allow_html=True)
        if st.form_submit_button("💾 Save Profile & Update Squad Sync →", use_container_width=True):
            db.save_profile(user["id"], {
                "name": name, "college": college, "attendance": att,
                "min_attendance": mn, "budget": bud, "food": food,
                "accommodation": acc, "interests": interests,
                "starting_city": city, "available_dates": p.get("available_dates", ""),
                "accessibility": "", "emergency_contact": emg,
            })
            st.success("Profile updated successfully!")
            st.rerun()

# ─────────────────────────────────────────────────────────────────────────────
# MAIN APP ROUTER
# ─────────────────────────────────────────────────────────────────────────────
def run():
    # ALWAYS inject CSS on every execution so it can never be stripped by reruns
    st.markdown(THEME_CSS, unsafe_allow_html=True)

    user = st.session_state.get("user")
    if not user:
        render_auth_view()
        return

    # Render Persistent Top Dashboard Header & Navigation
    render_top_dashboard(user)

    profile = db.get_profile(user["id"])
    groups = db.my_groups(user["id"])

    gid = st.session_state.get("gid")
    if groups and (not gid or gid not in [g["id"] for g in groups]):
        gid = groups[0]["id"]
        st.session_state["gid"] = gid

    top = st.session_state.get("top")
    nav = st.session_state.get("nav", "Dashboard")

    if nav == "Dashboard":
        page_dashboard(user, profile)
    elif nav == "Attendance":
        page_attendance(user, profile)
    elif nav == "Group":
        page_group(user, profile)
    elif nav == "Recommend":
        page_recommend(user, profile, gid)
    elif nav == "Budget":
        page_budget(user, profile, gid)
    elif nav == "Expenses":
        page_expenses(user, profile, gid)
    elif nav == "Itinerary":
        page_itinerary(user, profile, gid, top)
    elif nav == "Vote":
        page_vote(user, profile, gid, top)
    elif nav == "Safety":
        page_safety(user, profile, gid, top)
    elif nav == "Profile":
        page_profile(user, profile)
    else:
        page_dashboard(user, profile)

if __name__ == "__main__":
    run()
