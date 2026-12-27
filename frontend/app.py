import hmac
import os

import pandas as pd
import plotly.express as px
import requests
import streamlit as st

API_URL = os.getenv("API_URL", "http://127.0.0.1:8010")
TEAL, BLUE, AMBER, ROSE, SLATE = "#0F766E", "#2563EB", "#F59E0B", "#E11D48", "#94A3B8"
PALETTE = [TEAL, BLUE, AMBER, ROSE, "#7C3AED", "#0891B2"]

st.set_page_config(page_title="Smart Healthcare", page_icon="🏥", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
html, body, [class*="css"], .stMarkdown, button, input, textarea {font-family: 'Inter', sans-serif;}
#MainMenu, footer, [data-testid="stToolbar"], [data-testid="stDecoration"] {display: none;}
.block-container {padding-top: 2rem; max-width: 1300px;}

[data-testid="stSidebar"] {background: #0B1F33;}
[data-testid="stSidebar"] * {color: #E2E8F0;}
[data-testid="stSidebar"] hr {border-color: #1E3A5F;}
.brand {font-size: 1.25rem; font-weight: 700; color: #FFFFFF; margin-bottom: .2rem;}
.brand-sub {font-size: .8rem; color: #94A3B8; margin-bottom: 1.2rem;}

.page-title {font-size: 1.7rem; font-weight: 700; color: #0F172A; margin: 0;}
.page-sub {color: #64748B; margin: 0 0 1.4rem 0;}

.kpi {background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 14px;
      padding: 18px 20px; box-shadow: 0 1px 2px rgba(15,23,42,.04);}
.kpi-label {font-size: .78rem; font-weight: 600; letter-spacing: .04em;
            text-transform: uppercase; color: #64748B;}
.kpi-value {font-size: 2rem; font-weight: 700; color: #0F172A; line-height: 1.2;}
.kpi-note {font-size: .8rem; color: #64748B;}
.kpi-bar {height: 4px; border-radius: 4px; margin-bottom: 12px;}

[data-testid="stVerticalBlockBorderWrapper"] {background: #FFFFFF; border-radius: 14px;}
.result {background: linear-gradient(135deg, #0F766E, #0E9F8E); color: #FFFFFF;
         border-radius: 14px; padding: 22px 26px; margin-top: 1rem;}
.result b {font-size: 2.2rem;}
div.stButton > button, div[data-testid="stFormSubmitButton"] > button {
    background: #0F766E; color: #FFFFFF; border: 0; border-radius: 10px;
    padding: .55rem 1.4rem; font-weight: 600;}
div.stButton > button:hover, div[data-testid="stFormSubmitButton"] > button:hover {
    background: #0B5F59; color: #FFFFFF;}
</style>
""", unsafe_allow_html=True)


def get_secret(name):
    """Read a value from Streamlit secrets or an environment variable."""
    try:
        return str(st.secrets[name])
    except Exception:
        return os.getenv(name, "")


def get_password():
    """Password from Streamlit secrets or an environment variable. Empty means no login."""
    try:
        return str(st.secrets["APP_PASSWORD"])
    except Exception:
        return os.getenv("APP_PASSWORD", "")


def require_login():
    """Ask for the password. If no password is set (local use), skip the login."""
    password = get_password()
    if not password or st.session_state.get("authenticated"):
        return

    box = st.empty()
    with box.container():
        left, middle, right = st.columns([1, 1.2, 1])
        with middle:
            st.write("")
            st.write("")
            with st.container(border=True):
                st.markdown('<p class="page-title">🏥 Smart Healthcare</p>'
                            '<p class="page-sub">Enter the password to continue</p>',
                            unsafe_allow_html=True)
                with st.form("login"):
                    entered = st.text_input("Password", type="password")
                    submitted = st.form_submit_button("Sign in")
                if submitted and not hmac.compare_digest(entered.encode(), password.encode()):
                    st.error("Wrong password.")

    if submitted and hmac.compare_digest(entered.encode(), password.encode()):
        st.session_state.authenticated = True
        box.empty()
        return
    st.stop()


require_login()


def call_api(method, path, **kwargs):
    """Call the backend. Show a message and return None if it fails."""
    try:
        kwargs["headers"] = {"X-API-Token": get_secret("API_TOKEN")}
        response = requests.request(method, f"{API_URL}{path}", **kwargs)
        response.raise_for_status()
        return response.json()
    except requests.ConnectionError:
        st.error(f"Cannot reach the backend. Start it at {API_URL} and try again.")
    except requests.RequestException as error:
        st.error(f"Request failed: {error}")
    return None


def header(title, subtitle):
    st.markdown(f'<p class="page-title">{title}</p><p class="page-sub">{subtitle}</p>',
                unsafe_allow_html=True)


def kpi(column, label, value, note, color=TEAL):
    column.markdown(
        f'<div class="kpi"><div class="kpi-bar" style="background:{color}"></div>'
        f'<div class="kpi-label">{label}</div><div class="kpi-value">{value}</div>'
        f'<div class="kpi-note">{note}</div></div>', unsafe_allow_html=True)


def style(fig, height=320):
    fig.update_layout(height=height, margin=dict(l=10, r=10, t=10, b=10),
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      font=dict(family="Inter, sans-serif", color="#334155"),
                      legend=dict(orientation="h", y=-0.1), showlegend=True)
    return fig


def donut(counts):
    frame = pd.DataFrame({"name": counts.keys(), "value": counts.values()})
    fig = px.pie(frame, names="name", values="value", hole=0.62, color_discrete_sequence=PALETTE)
    fig.update_traces(textinfo="percent", sort=False)
    return style(fig)


def bars(counts, color=TEAL, horizontal=False):
    frame = pd.DataFrame({"name": counts.keys(), "value": counts.values()})
    if horizontal:
        fig = px.bar(frame.sort_values("value"), x="value", y="name", orientation="h")
    else:
        fig = px.bar(frame, x="name", y="value")
    fig.update_traces(marker_color=color, marker_cornerradius=6)
    fig.update_xaxes(title=None, showgrid=False)
    fig.update_yaxes(title=None, gridcolor="#E2E8F0")
    return style(fig)


def line(counts):
    frame = pd.DataFrame({"month": list(counts.keys()), "value": list(counts.values())})
    fig = px.area(frame, x="month", y="value")
    fig.update_traces(line_color=TEAL, fillcolor="rgba(15,118,110,0.15)")
    fig.update_xaxes(title=None, showgrid=False)
    fig.update_yaxes(title=None, gridcolor="#E2E8F0")
    return style(fig, 300)


def card(title, figure):
    with st.container(border=True):
        st.markdown(f"**{title}**")
        st.plotly_chart(figure, width="stretch", config={"displayModeBar": False})


# ---------- Sidebar ----------
with st.sidebar:
    st.markdown('<div class="brand">🏥 Smart Healthcare</div>'
                '<div class="brand-sub">Analytics &amp; AI platform</div>', unsafe_allow_html=True)
    page = st.radio("Navigation", ["Dashboard", "Patient Analytics", "Stay Prediction",
                                   "Medicine Inventory", "Patient Feedback", "AI Assistant"],
                    label_visibility="collapsed")
    st.divider()
    if get_password() and st.button("Log out"):
        st.session_state.logged_in = False
        st.rerun()
    st.caption("Demo project. Not for medical decisions.")
    if get_password() and st.button("Sign out"):
        st.session_state.authenticated = False
        st.rerun()


# ---------- Pages ----------
if page == "Dashboard":
    header("Hospital Overview", "Key numbers from your patient, inventory and feedback data")
    stats = call_api("GET", "/dashboard", timeout=30)
    analytics = call_api("GET", "/analytics", timeout=30)
    feedback = call_api("GET", "/feedback", timeout=30)
    low = call_api("GET", "/inventory/low-stock", timeout=30)

    if stats and analytics and feedback is not None and low is not None:
        ratings = list(feedback["rating"].values())
        c1, c2, c3, c4 = st.columns(4)
        kpi(c1, "Total patients", f"{stats['total_patients']:,}", "Records in database", TEAL)
        kpi(c2, "Average stay", f"{stats['avg_stay']} days", "Admission to discharge", BLUE)
        kpi(c3, "Low-stock medicines", len(low), "At or below reorder level", AMBER)
        kpi(c4, "Avg. feedback rating", f"{sum(ratings) / len(ratings):.2f} / 5",
            "Across all departments", ROSE)
        st.write("")
        left, right = st.columns(2)
        with left:
            card("Patients by medical condition", donut(analytics["Medical Condition"]))
        with right:
            card("Patients by admission type", bars(analytics["Admission Type"], BLUE))
        trend = call_api("GET", "/trends", timeout=30)
        if trend:
            card("Monthly admissions", line(trend))

elif page == "Patient Analytics":
    header("Patient Analytics", "How patients are distributed across the data")
    data = call_api("GET", "/analytics", timeout=30)
    if data:
        left, right = st.columns(2)
        with left:
            card("Medical condition", bars(data["Medical Condition"], TEAL, horizontal=True))
        with right:
            card("Gender", donut(data["Gender"]))
        card("Admission type", bars(data["Admission Type"], BLUE))

elif page == "Stay Prediction":
    header("Stay Prediction", "Estimate length of stay for a patient")
    st.caption("Demo model. It is only slightly better than guessing the average.")
    with st.container(border=True):
        with st.form("predict"):
            c1, c2 = st.columns(2)
            age = c1.number_input("Age", min_value=1, max_value=120, value=40)
            gender = c2.selectbox("Gender", ["Male", "Female"])
            condition = c1.selectbox("Medical condition", ["Diabetes", "Asthma", "Obesity",
                                     "Cancer", "Hypertension", "Arthritis"])
            admission = c2.selectbox("Admission type", ["Emergency", "Elective", "Urgent"])
            submitted = st.form_submit_button("Predict stay")
    if submitted:
        result = call_api("POST", "/predict", timeout=30, json={
            "age": age, "gender": gender, "condition": condition, "admission_type": admission})
        if result:
            st.markdown(f'<div class="result">Estimated stay<br><b>{result["predicted_days"]} days</b></div>',
                        unsafe_allow_html=True)

elif page == "Medicine Inventory":
    header("Medicine Inventory", "Medicines at or below their reorder level")
    items = call_api("GET", "/inventory/low-stock", timeout=30)
    if items is not None:
        frame = pd.DataFrame(items)
        if frame.empty:
            st.success("No medicines are at or below their reorder level.")
        else:
            frame["shortfall"] = frame["reorder_level"] - frame["quantity_available"]
            c1, c2, c3 = st.columns(3)
            kpi(c1, "Low-stock items", len(frame), "Need reordering", AMBER)
            kpi(c2, "Out of stock", int((frame["quantity_available"] == 0).sum()), "Quantity is zero", ROSE)
            kpi(c3, "Categories affected", frame["category"].nunique(), "Different categories", BLUE)
            st.write("")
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

elif page == "Patient Feedback":
    header("Patient Feedback", "What patients say about the hospital")
    st.caption("Demo data: this feedback was randomly generated.")
    data = call_api("GET", "/feedback", timeout=30)
    if data:
        left, right = st.columns(2)
        with left:
            card("Feedback by sentiment", donut(data["sentiment"]))
        with right:
            card("Average rating by department", bars(data["rating"], AMBER))

elif page == "AI Assistant":
    header("AI Assistant", "Ask general healthcare education questions")
    if "messages" not in st.session_state:
        st.session_state.messages = []
    for message in st.session_state.messages:
        st.chat_message(message["role"]).write(message["content"])

    question = st.chat_input("Ask a healthcare education question")
    if question:
        st.session_state.messages.append({"role": "user", "content": question})
        st.chat_message("user").write(question)
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                result = call_api("POST", "/chat", json={"question": question}, timeout=180)
            if result:
                st.write(result["answer"])
                st.session_state.messages.append({"role": "assistant", "content": result["answer"]})