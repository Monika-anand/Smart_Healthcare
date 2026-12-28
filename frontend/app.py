import hmac
import itertools
import os

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import requests
import streamlit as st

API_URL = os.getenv("API_URL", "http://127.0.0.1:8010")

# Colour palette (lavender / violet, inspired by the HealthPulse reference)
VIOLET, DEEP, LAVENDER = "#7C3AED", "#4C1D95", "#A78BFA"
AQUA, PINK, AMBER, BLUE = "#2DD4BF", "#F472B6", "#FBBF24", "#60A5FA"
PALETTE = [VIOLET, AQUA, PINK, AMBER, BLUE, "#C4B5FD"]

PAGES = ["Dashboard", "Patient Analytics", "Stay Prediction",
         "Inventory", "Feedback", "AI Assistant"]

st.set_page_config(page_title="Smart Healthcare", page_icon="🏥", layout="wide",
                   initial_sidebar_state="collapsed")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
html, body, .stApp, .stApp p, .stApp label, .stApp input, .stApp textarea, .stApp button,
.stApp li, .stApp h1, .stApp h2, .stApp h3, .stApp [data-baseweb="select"],
.stApp [data-testid="stMarkdownContainer"], .stApp [data-testid="stChatMessage"],
.kpi, .mini, .result, .hero, .chip, .brand, .user {
    font-family: 'Inter', sans-serif !important;}
#MainMenu, footer, header[data-testid="stHeader"], [data-testid="stToolbar"],
[data-testid="stDecoration"], [data-testid="stSidebar"],
[data-testid="stSidebarCollapsedControl"], [data-testid="collapsedControl"] {display: none;}

.stApp {background: linear-gradient(135deg, #B7B1F2 0%, #D6D2F8 45%, #E9E7FB 100%);}
.stMainBlockContainer, .block-container {
    max-width: 1340px; margin: 1.3rem auto; padding: 1.5rem 2rem 2.2rem !important;
    background: #F6F6FC; border-radius: 30px; border: 8px solid rgba(255,255,255,.6);
    box-shadow: 0 24px 60px rgba(76,29,149,.20);}

/* ---------- header ---------- */
.brand {display: flex; align-items: center; gap: 10px; font-weight: 800;
        font-size: 1.15rem; color: #15132B;}
.logo {position: relative; width: 44px; height: 28px;}
.logo i {position: absolute; top: 0; width: 28px; height: 28px; border-radius: 50%;}
.logo i:first-child {left: 0; background: #60A5FA;}
.logo i:last-child {left: 14px; background: #7C3AED; opacity: .95;}
.user {display: flex; align-items: center; justify-content: flex-end; gap: 10px;}
.avatar {width: 38px; height: 38px; border-radius: 50%; color: #fff; font-weight: 700;
         font-size: .8rem; display: flex; align-items: center; justify-content: center;
         background: linear-gradient(135deg, #7C3AED, #F472B6);}
.user b {display: block; font-size: .85rem; color: #15132B; line-height: 1.1;}
.user small {color: #8C8AA7; font-size: .72rem;}

.st-key-nav [data-testid="stRadioGroup"] {
    background: #fff; padding: 5px; border-radius: 999px; gap: 2px; flex-wrap: nowrap;
    justify-content: center; box-shadow: 0 1px 4px rgba(76,29,149,.10);}
.st-key-nav [data-testid="stRadioOption"] {
    padding: 7px 13px; border-radius: 999px; margin: 0; cursor: pointer;
    white-space: nowrap; transition: background .15s;}
.st-key-nav [data-testid="stRadioOption"] > div > div:first-child {display: none;}
.st-key-nav [data-testid="stRadioOption"] p {font-weight: 600; font-size: .83rem;
    color: #6B6890; margin: 0;}
.st-key-nav [data-testid="stRadioOption"]:hover {background: #F1EEFD;}
.st-key-nav [data-testid="stRadioOption"][data-selected="true"] {
    background: linear-gradient(135deg, #7C3AED, #5B21B6);
    box-shadow: 0 6px 14px rgba(124,58,237,.35);}
.st-key-nav [data-testid="stRadioOption"][data-selected="true"] p {color: #fff;}

.st-key-signout button {background: #fff; color: #5B21B6; border: 1px solid #E4E0F7;
    padding: .3rem 1rem; border-radius: 999px; font-weight: 600; font-size: .8rem;}
.st-key-signout button:hover {background: #F1EEFD; color: #4C1D95; border-color: #C4B5FD;}

/* ---------- headings ---------- */
.page-title {font-size: 2.1rem; font-weight: 800; color: #15132B; margin: 0; line-height: 1.15;}
.page-sub {color: #8C8AA7; margin: .3rem 0 0 0; font-size: .92rem;}
.chip {display: inline-block; background: #EDE9FE; color: #5B21B6; font-weight: 600;
       font-size: .78rem; padding: 6px 14px; border-radius: 999px;}

/* ---------- cards ---------- */
[class*="st-key-card_"] {background: #fff; border: 1px solid #ECEBF7; border-radius: 22px;
    padding: 18px 20px; box-shadow: 0 2px 10px rgba(76,29,149,.05);}
.card-title {font-weight: 700; color: #15132B; font-size: 1rem; margin: 0 0 .1rem 0;}
.card-sub {color: #8C8AA7; font-size: .78rem; margin: 0;}

.kpi {background: #fff; border: 1px solid #ECEBF7; border-radius: 22px; padding: 18px 20px;
      box-shadow: 0 2px 10px rgba(76,29,149,.05);}
.kpi-top {display: flex; align-items: center; gap: 10px; margin-bottom: 10px;}
.kpi-icon {width: 34px; height: 34px; border-radius: 50%; display: flex;
           align-items: center; justify-content: center; font-size: 1rem;}
.kpi-label {font-weight: 600; color: #4B4870; font-size: .9rem;}
.kpi-value {font-size: 2.05rem; font-weight: 800; color: #15132B; line-height: 1.1;}
.kpi-note {color: #8C8AA7; font-size: .78rem; margin-top: 4px;}

.st-key-filters {background: #fff; border: 1px solid #ECEBF7; border-radius: 22px;
                 padding: 16px 20px 6px; margin: 1.1rem 0 1rem;
                 box-shadow: 0 2px 10px rgba(76,29,149,.05);}
.st-key-filters label p {font-size: .74rem; font-weight: 700; color: #8C8AA7;
                         text-transform: uppercase; letter-spacing: .04em;}
[data-baseweb="select"] > div {border-radius: 12px; border-color: #E4E0F7; background: #FAF9FF;}
[data-baseweb="tag"] {background: #EDE9FE !important; border-radius: 8px;}
[data-baseweb="tag"] span {color: #5B21B6 !important; font-weight: 600;}

.mini {background: #fff; border: 1px solid #ECEBF7; border-radius: 22px; padding: 16px 20px;
       box-shadow: 0 2px 10px rgba(76,29,149,.05); margin-bottom: 1rem;}
.mini b {font-size: 1.7rem; color: #15132B; display: block; line-height: 1.2;}
.mini span {color: #8C8AA7; font-size: .8rem; font-weight: 600;}

.result {background: linear-gradient(135deg, #7C3AED, #4C1D95); color: #fff;
         border-radius: 22px; padding: 28px; min-height: 270px;
         box-shadow: 0 16px 34px rgba(124,58,237,.32);}
.result small {opacity: .75; font-weight: 600; letter-spacing: .05em; text-transform: uppercase;}
.result .big {font-size: 3.6rem; font-weight: 800; line-height: 1.1; margin: 10px 0 4px;}
.result p {opacity: .8; margin: 0; font-size: .85rem;}

/* ---------- buttons ---------- */
div.stButton > button, div[data-testid="stFormSubmitButton"] > button {
    background: linear-gradient(135deg, #7C3AED, #5B21B6); color: #fff; border: 0;
    border-radius: 999px; padding: .55rem 1.5rem; font-weight: 600;
    box-shadow: 0 6px 14px rgba(124,58,237,.28);}
div.stButton > button:hover, div[data-testid="stFormSubmitButton"] > button:hover {
    background: linear-gradient(135deg, #6D28D9, #4C1D95); color: #fff;}
.st-key-reset button {background: #fff; color: #5B21B6; border: 1px solid #E4E0F7; box-shadow: none;}
.st-key-reset button:hover {background: #F1EEFD; color: #4C1D95;}

/* ---------- login ---------- */
.hero {background: linear-gradient(150deg, #7C3AED 0%, #4C1D95 100%); color: #fff;
       border-radius: 26px; padding: 44px 40px; min-height: 560px; position: relative;
       overflow: hidden;}
.hero:before {content: ""; position: absolute; width: 320px; height: 320px; border-radius: 50%;
              background: rgba(255,255,255,.09); right: -90px; top: -80px;}
.hero:after {content: ""; position: absolute; width: 220px; height: 220px; border-radius: 50%;
             background: rgba(45,212,191,.28); right: 40px; bottom: -90px;}
.hero h1 {font-size: 2.5rem; line-height: 1.15; font-weight: 800; margin: 26px 0 14px;
          position: relative; z-index: 1; color: #fff;}
.hero p {opacity: .82; max-width: 380px; position: relative; z-index: 1;}
.hero ul {list-style: none; padding: 0; margin: 28px 0 0; position: relative; z-index: 1;}
.hero li {background: rgba(255,255,255,.13); border-radius: 14px; padding: 12px 16px;
          margin-bottom: 10px; font-weight: 600; font-size: .9rem; max-width: 360px;}
.hero .brand {color: #fff; position: relative; z-index: 1;}
.login-title {font-size: 1.8rem; font-weight: 800; color: #15132B; margin: 4.5rem 0 .2rem;}
</style>
""", unsafe_allow_html=True)


# ---------- helpers ----------
def get_secret(name):
    """Read a value from Streamlit secrets or an environment variable."""
    try:
        return str(st.secrets[name])
    except Exception:
        return os.getenv(name, "")


def auth_headers():
    return {"X-API-Token": get_secret("API_TOKEN")}


@st.cache_data(ttl=120, show_spinner=False)
def cached_get(path, params=()):
    response = requests.get(f"{API_URL}{path}", params=list(params),
                            headers=auth_headers(), timeout=90)
    response.raise_for_status()
    return response.json()


def show_error(error):
    if isinstance(error, requests.ConnectionError):
        st.error(f"Cannot reach the backend. Start it at {API_URL} and try again.")
    else:
        st.error(f"Request failed: {error}")


def api_get(path, params=()):
    try:
        return cached_get(path, tuple(params))
    except requests.RequestException as error:
        show_error(error)
    return None


def api_post(path, payload, timeout=180):
    try:
        response = requests.post(f"{API_URL}{path}", json=payload,
                                 headers=auth_headers(), timeout=timeout)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as error:
        show_error(error)
    return None


def brand(dark=False):
    return ('<div class="brand"><div class="logo"><i></i><i></i></div>'
            'Smart Healthcare</div>')


def header(title, subtitle, right=""):
    left, side = st.columns([3, 2], vertical_alignment="bottom")
    left.markdown(f'<div class="page-title">{title}</div><div class="page-sub">{subtitle}</div>',
                  unsafe_allow_html=True)
    if right:
        side.markdown(f'<div style="text-align:right">{right}</div>', unsafe_allow_html=True)


def kpi(column, icon, label, value, note, tint="#EDE9FE", color=VIOLET):
    column.markdown(
        f'<div class="kpi"><div class="kpi-top">'
        f'<span class="kpi-icon" style="background:{tint};color:{color}">{icon}</span>'
        f'<span class="kpi-label">{label}</span></div>'
        f'<div class="kpi-value">{value}</div><div class="kpi-note">{note}</div></div>',
        unsafe_allow_html=True)


# ---------- charts ----------
def style(fig, height=300):
    fig.update_layout(height=height, margin=dict(l=8, r=8, t=8, b=8),
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      font=dict(family="Inter, sans-serif", color="#4B4870", size=12),
                      legend=dict(orientation="h", y=-0.12, x=0.5, xanchor="center"),
                      hoverlabel=dict(bgcolor="#15132B", font_color="#fff", bordercolor="#15132B"))
    return fig


def donut(counts, centre=""):
    frame = pd.DataFrame({"name": list(counts), "value": list(counts.values())})
    fig = px.pie(frame, names="name", values="value", hole=0.6, color_discrete_sequence=PALETTE)
    fig.update_traces(textinfo="percent", sort=False, textfont=dict(color="#fff", size=11),
                      insidetextorientation="horizontal", textposition="inside",
                      marker=dict(line=dict(color="#fff", width=3)))
    if centre:
        fig.add_annotation(text=f"<b style='font-size:22px;color:#15132B'>{centre}</b>",
                           showarrow=False)
    return style(fig, 290)


def bars(counts, color=VIOLET, horizontal=False):
    frame = pd.DataFrame({"name": list(counts), "value": list(counts.values())})
    if horizontal:
        fig = px.bar(frame.sort_values("value"), x="value", y="name", orientation="h")
    else:
        fig = px.bar(frame, x="name", y="value")
    fig.update_traces(marker_color=color, marker_cornerradius=10)
    fig.update_xaxes(title=None, showgrid=False)
    fig.update_yaxes(title=None, gridcolor="#EEEDF8", zeroline=False)
    fig.update_layout(bargap=0.45, showlegend=False)
    return style(fig, 290)


def trend(counts):
    frame = pd.DataFrame({"month": list(counts), "value": list(counts.values())})
    fig = go.Figure(go.Scatter(x=frame["month"], y=frame["value"], mode="lines",
                               line=dict(color=VIOLET, width=3, shape="spline"),
                               fill="tozeroy", fillcolor="rgba(124,58,237,0.10)"))
    fig.update_xaxes(title=None, showgrid=False)
    fig.update_yaxes(title=None, gridcolor="#EEEDF8", zeroline=False)
    fig.update_layout(showlegend=False)
    return style(fig, 300)


card_ids = itertools.count()


def panel():
    """A white rounded card that other widgets can be placed in."""
    return st.container(key=f"card_{next(card_ids)}")


def card(title, subtitle, figure):
    with panel():
        st.markdown(f'<div class="card-title">{title}</div><div class="card-sub">{subtitle}</div>',
                    unsafe_allow_html=True)
        st.plotly_chart(figure, width="stretch", config={"displayModeBar": False})


# ---------- login ----------
def get_password():
    return get_secret("APP_PASSWORD")


def require_login():
    """Ask for the password. If no password is set (local use), skip the login."""
    password = get_password()
    if not password or st.session_state.get("authenticated"):
        return

    box = st.empty()
    with box.container():
        left, right = st.columns([1.2, 1], gap="large")
        left.markdown(
            f'<div class="hero">{brand()}<h1>Smarter care, backed by data.</h1>'
            '<p>Track patients, medicines and feedback in one place, and ask the '
            'AI assistant health education questions.</p><ul>'
            '<li>📊 Live dashboard with filters</li><li>⏱ Length of stay estimates</li>'
            '<li>💊 Low-stock medicine alerts</li><li>🤖 Healthcare AI assistant</li></ul></div>',
            unsafe_allow_html=True)
        with right:
            st.markdown('<div class="login-title">Welcome back</div>'
                        '<div class="page-sub" style="margin-bottom:1.2rem">'
                        'Sign in with the password to open the dashboard.</div>',
                        unsafe_allow_html=True)
            with st.form("login", border=False):
                entered = st.text_input("Password", type="password", placeholder="Enter password")
                submitted = st.form_submit_button("Sign in", width="stretch")
            if submitted and not hmac.compare_digest(entered.encode(), password.encode()):
                st.error("Wrong password.")

    if submitted and hmac.compare_digest(entered.encode(), password.encode()):
        st.session_state.authenticated = True
        box.empty()
        return
    st.stop()


require_login()

# ---------- top bar ----------
top_left, top_mid, top_right = st.columns([1.8, 5, 1.9], vertical_alignment="center")
top_left.markdown(brand(), unsafe_allow_html=True)
page = top_mid.radio("Navigation", PAGES, horizontal=True, key="nav",
                     label_visibility="collapsed")
with top_right:
    chip, button = st.columns([1.5, 1], vertical_alignment="center")
    chip.markdown('<div class="user"><div class="avatar">HA</div>'
                  '<div><b>Admin</b><small>Hospital</small></div></div>', unsafe_allow_html=True)
    if get_password():
        if button.button("Sign out", key="signout"):
            st.session_state.authenticated = False
            st.rerun()
st.write("")

# ---------- filters ----------
def reset_filters():
    st.session_state.pop("filters", None)


def filter_bar():
    """Draw the filter row and return (query params, whether any filter is active)."""
    options = api_get("/filters")
    if not options:
        st.stop()
    years = list(range(options["year_min"], options["year_max"] + 1))
    saved = st.session_state.get("filters") or {
        "condition": [], "gender": [], "admission": [], "years": (years[0], years[-1])}

    with st.container(key="filters"):
        c1, c2, c3, c4, c5 = st.columns([1.5, 1.1, 1.4, 1.6, .6], vertical_alignment="bottom")
        condition = c1.multiselect("Medical condition", options["conditions"],
                                   default=saved["condition"], placeholder="All conditions")
        gender = c2.multiselect("Gender", options["genders"], default=saved["gender"],
                                placeholder="All")
        admission = c3.multiselect("Admission type", options["admission_types"],
                                   default=saved["admission"], placeholder="All types")
        first, last = c4.select_slider("Admission year", options=years, value=saved["years"])
        c5.button("Reset", key="reset", on_click=reset_filters, width="stretch")

    # Remember the choices so they stay when moving between pages
    st.session_state.filters = {"condition": condition, "gender": gender,
                                "admission": admission, "years": (first, last)}

    params = [("condition", v) for v in condition]
    params += [("gender", v) for v in gender]
    params += [("admission_type", v) for v in admission]
    if first != years[0]:
        params.append(("year_from", first))
    if last != years[-1]:
        params.append(("year_to", last))
    return params, bool(params)


def load_overview():
    params, filtered = filter_bar()
    data = api_get("/overview", params)
    everyone = api_get("/overview") if filtered else data
    if not data or not everyone:
        st.stop()
    return data, everyone, filtered


# ---------- pages ----------
if page == "Dashboard":
    header("Overview of Hospital", "Harmonious care: patients, stays and admissions at a glance")
    data, everyone, filtered = load_overview()

    if data["total"] == 0:
        st.warning("No patients match these filters. Try clearing some of them.")
    else:
        share = f"{100 * data['total'] / everyone['total']:.0f}% of all patients" if filtered \
            else "All records in database"
        c1, c2, c3, c4 = st.columns(4)
        kpi(c1, "👥", "Total patients", f"{data['total']:,}", share)
        kpi(c2, "⏱", "Average stay", f"{data['avg_stay']} days", "Admission to discharge",
            "#CCFBF1", "#0D9488")
        kpi(c3, "🎂", "Average age", f"{data['avg_age']} yrs", "Across selected patients",
            "#FCE7F3", "#DB2777")
        kpi(c4, "🚑", "Emergency share", f"{data['emergency_pct']}%", "Of selected admissions",
            "#FEF3C7", "#D97706")
        st.write("")

        left, right = st.columns([1.1, 1])
        with left:
            card("Patients by medical condition", "Share of the selected patients",
                 donut(data["by_condition"], f"{data['total']:,}"))
        with right:
            card("Patients by admission type", "Elective, urgent and emergency",
                 bars(data["by_admission"], VIOLET))

        left, right = st.columns([2.2, 1])
        with left:
            card("Monthly admissions", "Patients admitted each month", trend(data["by_month"]))
        with right:
            low = api_get("/inventory/low-stock") or []
            feedback = api_get("/feedback")
            rating = ""
            if feedback:
                values = list(feedback["rating"].values())
                rating = f"{sum(values) / len(values):.2f} / 5"
            st.markdown(f'<div class="mini"><span>💊 Low-stock medicines</span><b>{len(low)}</b>'
                        '<span>At or below reorder level</span></div>'
                        f'<div class="mini"><span>⭐ Average feedback rating</span><b>{rating}</b>'
                        '<span>Across all departments</span></div>', unsafe_allow_html=True)

elif page == "Patient Analytics":
    header("Patient Analytics", "Break the selected patients down by age, gender and test results")
    data, everyone, filtered = load_overview()

    if data["total"] == 0:
        st.warning("No patients match these filters. Try clearing some of them.")
    else:
        c1, c2, c3 = st.columns(3)
        with c1:
            card("Age groups", "Patients per age band", bars(data["by_age_group"], AQUA))
        with c2:
            card("Gender", "Share of patients", donut(data["by_gender"]))
        with c3:
            card("Test results", "Normal, abnormal, inconclusive", donut(data["by_result"]))
        card("Medical conditions", "Number of patients per condition",
             bars(data["by_condition"], VIOLET, horizontal=True))

elif page == "Stay Prediction":
    header("Stay Prediction", "Estimate the length of stay for a patient")
    st.caption("Demo model. It is only slightly better than guessing the average.")
    left, right = st.columns([1.3, 1], gap="large")
    with left:
        with panel():
            with st.form("predict", border=False):
                c1, c2 = st.columns(2)
                age = c1.number_input("Age", min_value=1, max_value=120, value=40)
                gender = c2.selectbox("Gender", ["Male", "Female"])
                condition = c1.selectbox("Medical condition", ["Diabetes", "Asthma", "Obesity",
                                         "Cancer", "Hypertension", "Arthritis"])
                admission = c2.selectbox("Admission type", ["Emergency", "Elective", "Urgent"])
                submitted = st.form_submit_button("Predict stay")
    if submitted:
        result = api_post("/predict", {"age": age, "gender": gender, "condition": condition,
                                       "admission_type": admission}, timeout=30)
        st.session_state.prediction = result["predicted_days"] if result else None
    with right:
        value = st.session_state.get("prediction")
        shown = f"{value} days" if value is not None else "-"
        st.markdown(f'<div class="result"><small>Estimated stay</small>'
                    f'<div class="big">{shown}</div>'
                    '<p>Fill in the form and press Predict stay. This is a demo estimate and '
                    'must not be used for medical decisions.</p></div>', unsafe_allow_html=True)

elif page == "Inventory":
    header("Medicine Inventory", "Medicines at or below their reorder level")
    items = api_get("/inventory/low-stock")
    if items is not None:
        frame = pd.DataFrame(items)
        if frame.empty:
            st.success("No medicines are at or below their reorder level.")
        else:
            frame["shortfall"] = frame["reorder_level"] - frame["quantity_available"]
            c1, c2, c3 = st.columns(3)
            kpi(c1, "💊", "Low-stock items", len(frame), "Need reordering", "#FEF3C7", "#D97706")
            kpi(c2, "⛔", "Out of stock", int((frame["quantity_available"] == 0).sum()),
                "Quantity is zero", "#FFE4E6", "#E11D48")
            kpi(c3, "🗂", "Categories affected", frame["category"].nunique(),
                "Different categories")
            st.write("")
            with panel():
                f1, f2 = st.columns([2, 1])
                search = f1.text_input("Search medicine", placeholder="Type a medicine name")
                category = f2.selectbox("Category", ["All"] + sorted(frame["category"].unique()))
                if search:
                    frame = frame[frame["medicine_name"].str.contains(search, case=False)]
                if category != "All":
                    frame = frame[frame["category"] == category]
                st.dataframe(
                    frame.sort_values("shortfall", ascending=False), hide_index=True,
                    width="stretch",
                    column_config={"unit_price": st.column_config.NumberColumn("Unit price", format="₹%.2f"),
                                   "shortfall": st.column_config.NumberColumn("Shortfall")})

elif page == "Feedback":
    header("Patient Feedback", "What patients say about the hospital",
           '<span class="chip">Demo data: randomly generated</span>')
    data = api_get("/feedback")
    if data:
        sentiment = data["sentiment"]
        responses = sum(sentiment.values())
        ratings = list(data["rating"].values())
        c1, c2, c3 = st.columns(3)
        kpi(c1, "💬", "Responses", f"{responses:,}", "Feedback entries")
        kpi(c2, "😊", "Positive", f"{100 * sentiment.get('Positive', 0) / responses:.0f}%",
            "Of all responses", "#CCFBF1", "#0D9488")
        kpi(c3, "⭐", "Average rating", f"{sum(ratings) / len(ratings):.2f} / 5",
            "Across departments", "#FEF3C7", "#D97706")
        st.write("")
        left, right = st.columns(2)
        with left:
            card("Feedback by sentiment", "Positive, neutral and negative", donut(sentiment))
        with right:
            card("Average rating by department", "Out of 5", bars(data["rating"], AMBER))

elif page == "AI Assistant":
    header("AI Assistant", "Ask general healthcare education questions")
    if "messages" not in st.session_state:
        st.session_state.messages = []

    pending = None
    if not st.session_state.messages:
        st.markdown('<div class="card-sub" style="margin-bottom:.5rem">Try one of these:</div>',
                    unsafe_allow_html=True)
        ideas = ["What are the symptoms of diabetes?", "How can I lower high blood pressure?",
                 "What causes asthma attacks?"]
        for column, idea in zip(st.columns(3), ideas):
            if column.button(idea, key=idea, width="stretch"):
                pending = idea

    for message in st.session_state.messages:
        st.chat_message(message["role"]).write(message["content"])

    question = st.chat_input("Ask a healthcare education question") or pending
    if question:
        st.session_state.messages.append({"role": "user", "content": question})
        st.chat_message("user").write(question)
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                result = api_post("/chat", {"question": question})
            if result:
                st.write(result["answer"])
                st.session_state.messages.append({"role": "assistant", "content": result["answer"]})