import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
import requests
import folium
from streamlit_folium import st_folium
from datetime import datetime, timezone

st.set_page_config(
    page_title="EcoScenseAI",
    page_icon="🌍",
    layout="wide"
)

POLLUTANTS = ["PM2.5", "PM10", "CO", "NO2", "SO2", "O3"]
REQUIRED = ["Province", "City", "Date"] + POLLUTANTS

CITIES = {
    "Haripur": ("Khyber Pakhtunkhwa", 33.9946, 72.9341),
    "Peshawar": ("Khyber Pakhtunkhwa", 34.0151, 71.5249),
    "Abbottabad": ("Khyber Pakhtunkhwa", 34.1688, 73.2215),
    "Swat": ("Khyber Pakhtunkhwa", 35.2227, 72.4258),
    "Mardan": ("Khyber Pakhtunkhwa", 34.1989, 72.0401),
    "Islamabad": ("Islamabad Capital Territory", 33.6844, 73.0479),
    "Rawalpindi": ("Punjab", 33.5651, 73.0169),
    "Lahore": ("Punjab", 31.5204, 74.3587),
    "Faisalabad": ("Punjab", 31.4504, 73.1350),
    "Multan": ("Punjab", 30.1575, 71.5249),
    "Gujranwala": ("Punjab", 32.1877, 74.1945),
    "Sialkot": ("Punjab", 32.4945, 74.5229),
    "Bahawalpur": ("Punjab", 29.3956, 71.6836),
    "Karachi": ("Sindh", 24.8607, 67.0011),
    "Hyderabad": ("Sindh", 25.3960, 68.3578),
    "Sukkur": ("Sindh", 27.7052, 68.8574),
    "Quetta": ("Balochistan", 30.1798, 66.9750),
    "Gwadar": ("Balochistan", 25.1264, 62.3225),
    "Gilgit": ("Gilgit-Baltistan", 35.9208, 74.3089),
    "Skardu": ("Gilgit-Baltistan", 35.2971, 75.6333),
    "Muzaffarabad": ("Azad Jammu and Kashmir", 34.3700, 73.4700)
}

STATUS_COLORS = {
    "Good": "#00a86b",
    "Moderate": "#e5bd24",
    "Unhealthy for Sensitive Groups": "#f28c28",
    "Unhealthy": "#e34242",
    "Very Unhealthy": "#8b4aa8",
    "Hazardous": "#7e0023",
    "Unavailable": "#9aa5b1"
}


# --------------------------------------------------
# PAGE DESIGN
# --------------------------------------------------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"], .stApp {
    font-family: 'Manrope', sans-serif;
}

.stApp {
    background: #eaf1ef;
}

.block-container {
    max-width: 1400px;
    width: 100%;
    padding: 4rem 2rem 1rem;
    margin: 0 auto;
    box-sizing: border-box;
}

/* ---------- Hero ---------- */
.hero {
    background: #0b3b3c;
    color: #ffffff;
    border-radius: 18px;
    padding: 30px 30px 0;
    margin-bottom: 22px;
    overflow: hidden;
}

.hero {
    text-align: center;
}

.hero-row {
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    gap: 14px;
}

.hero h1 {
    color: #ffffff;
    font-size: clamp(26px, 3.2vw, 38px);
    font-weight: 800;
    letter-spacing: -0.02em;
    line-height: 1.15;
    margin: 0;
    padding: 0;
}

.hero p {
    color: #a9cbc6;
    margin: 6px 0 0;
    font-size: 15px;
    line-height: 1.5;
}

.hero-time {
    background: rgba(255,255,255,0.10);
    border: 1px solid rgba(255,255,255,0.18);
    border-radius: 999px;
    padding: 6px 14px;
    font-size: 13px;
    color: #d8ece8;
    white-space: nowrap;
}

.scale {
    display: flex;
    height: 8px;
    margin: 22px -30px 0;
}

.scale span { flex: 1; }

/* ---------- Cards ---------- */
.kpi {
    background: #ffffff;
    border-radius: 14px;
    padding: 16px 18px;
    border-left: 6px solid var(--accent, #0b3b3c);
    box-shadow: 0 1px 2px rgba(11,59,60,0.08);
    height: 100%;
}

.kpi .label {
    color: #5b7471;
    font-size: 13px;
    font-weight: 600;
}

.kpi .value {
    color: #0b3b3c;
    font-size: 30px;
    font-weight: 800;
    letter-spacing: -0.02em;
    line-height: 1.2;
    margin-top: 2px;
}

.kpi .sub {
    color: #7d928f;
    font-size: 12.5px;
    margin-top: 2px;
}

.panel-title {
    color: #0b3b3c;
    font-size: 18px;
    font-weight: 800;
    margin: 26px 0 8px;
}

.badge {
    display: inline-block;
    color: #fff;
    font-weight: 700;
    font-size: 13px;
    padding: 4px 12px;
    border-radius: 999px;
}

.city-card {
    background: #ffffff;
    border-radius: 14px;
    padding: 18px;
    box-shadow: 0 1px 2px rgba(11,59,60,0.08);
}

.city-card .name {
    color: #0b3b3c;
    font-size: 22px;
    font-weight: 800;
    line-height: 1.2;
}

.city-card .prov {
    color: #7d928f;
    font-size: 13px;
    margin-bottom: 12px;
}

.city-card .big {
    font-size: 56px;
    font-weight: 800;
    letter-spacing: -0.03em;
    line-height: 1;
    margin: 8px 0;
}

/* ---------- Streamlit parts ---------- */
section[data-testid="stSidebar"] {
    min-width: 280px;
    background: #ffffff;
    border-right: 1px solid #d3e3df;
}

section[data-testid="stSidebar"] > div {
    width: 100%;
}

section[data-testid="stSidebar"] [data-testid="stSidebarContent"] {
    padding: 1rem;
    overflow-x: hidden;
    box-sizing: border-box;
}

div[data-testid="stMetric"] {
    background: white;
    border: 1px solid #d3e3df;
    border-radius: 13px;
    padding: 14px;
}

div[data-testid="stMetricValue"] {
    color: #0b3b3c;
    font-weight: 800;
}

div.stButton > button, div.stDownloadButton > button {
    border-radius: 10px;
    font-weight: 700;
}

.stTabs [data-baseweb="tab"] {
    font-weight: 700;
}
</style>
""", unsafe_allow_html=True)


def hero(title, subtitle):
    now = datetime.now().strftime("%d %b %Y")
    scale = "".join(
        f'<span style="background:{c}"></span>'
        for c in ["#00a86b", "#e5bd24", "#f28c28", "#e34242", "#8b4aa8", "#7e0023"]
    )
    st.markdown(
        f'<div class="hero"><div class="hero-row"><div>'
        f'<h1>{title}</h1><p>{subtitle}</p></div>'
        f'<div class="hero-time">{now}</div></div>'
        f'<div class="scale">{scale}</div></div>',
        unsafe_allow_html=True
    )


def kpi(label, value, sub="", accent="#0b3b3c"):
    return (
        f'<div class="kpi" style="--accent:{accent}">'
        f'<div class="label">{label}</div>'
        f'<div class="value">{value}</div>'
        f'<div class="sub">{sub}</div></div>'
    )


def section(title):
    st.markdown(f'<div class="panel-title">{title}</div>', unsafe_allow_html=True)


# --------------------------------------------------
# AQI FUNCTIONS
# --------------------------------------------------

def aqi_status(a):

    if a is None or pd.isna(a):
        return "Unavailable"

    if a <= 50:
        return "Good"

    if a <= 100:
        return "Moderate"

    if a <= 150:
        return "Unhealthy for Sensitive Groups"

    if a <= 200:
        return "Unhealthy"

    if a <= 300:
        return "Very Unhealthy"

    return "Hazardous"


def aqi_color(a):

    if a is None or pd.isna(a):
        return "#9aa5b1"

    if a <= 50:
        return "#00a86b"

    if a <= 100:
        return "#e5bd24"

    if a <= 150:
        return "#f28c28"

    if a <= 200:
        return "#e34242"

    if a <= 300:
        return "#8b4aa8"

    return "#7e0023"


def pm25_to_aqi(v):

    if pd.isna(v) or v < 0:
        return np.nan

    ranges = [
        (0, 12, 0, 50),
        (12.1, 35.4, 51, 100),
        (35.5, 55.4, 101, 150),
        (55.5, 150.4, 151, 200),
        (150.5, 250.4, 201, 300),
        (250.5, 350.4, 301, 400),
        (350.5, 500.4, 401, 500)
    ]

    v = round(float(v), 1)

    for lo, hi, al, ah in ranges:

        if lo <= v <= hi:
            return round((ah-al)/(hi-lo)*(v-lo)+al)

    return 500 if v > 500.4 else 0


def val(data, key):

    try:
        x = data.get(key) if data else None
        return None if x is None else float(x)

    except (ValueError, TypeError, AttributeError):
        return None


def fmt(x, unit=""):

    if x is None or pd.isna(x):
        return "N/A"

    return f"{x:.2f} {unit}".strip()


# --------------------------------------------------
# LIVE DATA API FUNCTIONS
# --------------------------------------------------

def get_open(lat, lon):

    url = "https://air-quality-api.open-meteo.com/v1/air-quality"

    params = {
        "latitude": lat,
        "longitude": lon,
        "current": (
            "pm10,pm2_5,carbon_monoxide,nitrogen_dioxide,"
            "sulphur_dioxide,ozone"
        ),
        "timezone": "auto"
    }

    response = requests.get(
        url,
        params=params,
        timeout=30
    )

    response.raise_for_status()

    result = response.json()
    data = result.get("current")

    if not data:
        raise ValueError("Current pollution readings are unavailable")

    return data


def get_waqi(lat, lon, token):

    if not token:
        return None, "WAQI token not entered"

    try:

        response = requests.get(
            f"https://api.waqi.info/feed/geo:{lat};{lon}/",
            params={"token": token},
            timeout=18
        )

        response.raise_for_status()
        data = response.json()

        if data.get("status") != "ok":
            return None, str(data.get("data", "WAQI unavailable"))

        return data.get("data"), None

    except Exception as e:
        return None, str(e)


@st.cache_data(ttl=600, show_spinner=False)
def fetch(lat, lon, token):

    open_data = None
    waqi_data = None
    errors = []

    try:
        open_data = get_open(lat, lon)

    except Exception as e:
        errors.append("Open-Meteo: " + str(e))

    waqi_data, error = get_waqi(lat, lon, token)

    if error:
        errors.append("WAQI: " + error)

    return open_data, waqi_data, errors


@st.cache_data(ttl=600, show_spinner=False)
def fetch_all_cities():
    """One request for every city (Open-Meteo accepts many coordinates).
    Used for AQI-coloured map markers and the national overview."""

    names = list(CITIES)

    response = requests.get(
        "https://air-quality-api.open-meteo.com/v1/air-quality",
        params={
            "latitude": ",".join(str(CITIES[n][1]) for n in names),
            "longitude": ",".join(str(CITIES[n][2]) for n in names),
            "current": "pm10,pm2_5",
            "timezone": "auto"
        },
        timeout=30
    )

    response.raise_for_status()
    result = response.json()

    if isinstance(result, dict):
        result = [result]

    rows = []

    for name, item in zip(names, result):

        current = item.get("current") or {}
        pm25 = val(current, "pm2_5")

        rows.append({
            "City": name,
            "Province": CITIES[name][0],
            "PM2.5": pm25,
            "PM10": val(current, "pm10"),
            "AQI": pm25_to_aqi(pm25) if pm25 is not None else np.nan
        })

    out = pd.DataFrame(rows)
    out["Status"] = out["AQI"].apply(aqi_status)

    return out


def waqi_aqi(data):

    try:

        x = data.get("aqi") if data else None

        return None if x is None or str(x) == "-" else float(x)

    except (ValueError, TypeError):
        return None


# --------------------------------------------------
# AQI GAUGE
# --------------------------------------------------

def gauge(a):

    number = float(a) if a is not None and not pd.isna(a) else 0

    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=number,
            number={"font": {"size": 42}},
            title={"text": f"AQI — {aqi_status(a)}"},
            gauge={
                "axis": {"range": [0, 300]},
                "bar": {
                    "color": aqi_color(a),
                    "thickness": 0.28
                },
                "steps": [
                    {"range": [0, 50], "color": "#d9f4e7"},
                    {"range": [50, 100], "color": "#fff3bf"},
                    {"range": [100, 150], "color": "#ffe1c2"},
                    {"range": [150, 200], "color": "#ffd6d6"},
                    {"range": [200, 300], "color": "#eadcf2"}
                ]
            }
        )
    )

    fig.update_layout(
        height=290,
        margin=dict(l=20, r=20, t=65, b=5),
        paper_bgcolor="rgba(0,0,0,0)"
    )

    return fig


# --------------------------------------------------
# HEALTH GUIDANCE
# --------------------------------------------------

def guidance(a):

    if a is None or pd.isna(a):
        return (
            "AQI is unavailable. Check local official alerts "
            "and reduce time outdoors during smog or smoke."
        )

    if a <= 50:
        return "Air quality is generally good. You can do normal outdoor activities."

    if a <= 100:
        return (
            "Air quality is acceptable for most people. Very sensitive people "
            "may reduce long outdoor exercise."
        )

    if a <= 150:
        return (
            "Children, older adults, and people with asthma or heart/lung conditions "
            "should reduce long or heavy outdoor activities."
        )

    if a <= 200:
        return (
            "Air quality is unhealthy. Everyone should reduce heavy outdoor exercise; "
            "sensitive people should avoid outdoor exercise."
        )

    if a <= 300:
        return (
            "Air quality is very unhealthy. Avoid outdoor exercise "
            "and stay indoors when possible."
        )

    return (
        "Air quality is hazardous. Minimize outdoor activities "
        "and follow official health alerts."
    )


def health_page(a, city):

    st.header(f"🩺 Health Risks — {city}")

    if a is not None:
        st.plotly_chart(gauge(a), use_container_width=True)

    if a is not None:
        st.warning(f"AQI: {a:.0f} — {aqi_status(a)}")
    else:
        st.warning("AQI unavailable")

    st.info(guidance(a))

    st.subheader("Who should take extra precautions?")

    tips = {
        "Children":
            "Reduce outdoor games and running for children during periods of high pollution.",

        "Older adults":
            "Older adults should reduce unnecessary outdoor trips and contact a doctor if symptoms occur.",

        "Asthma / breathing patients":
            "Keep prescribed inhalers and action plans with you. Avoid exercise in smoke and polluted air.",

        "Heart patients":
            "Reduce strenuous activity during high pollution. Follow your doctor’s advice.",

        "General public":
            "Stay away from traffic fumes, check AQI alerts, and reduce outdoor exercise during high pollution."
    }

    for title, advice in tips.items():
        with st.expander(title):
            st.write(advice)

    st.subheader("Warning signs")

    st.write(
        "Coughing, eye or throat irritation, wheezing, shortness of breath "
        "or chest tightness may occur. For severe breathing difficulty "
        "or chest pain, seek urgent medical help."
    )

    st.caption(
        "This is general educational guidance, not a medical diagnosis. "
        "Follow advice from your doctor and official alerts."
    )


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

st.sidebar.title("EcoScenseAI")

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Live Monitoring",
        "Air Pollution",
        "Health Risks",
        "Precautions",
        "Dataset"
    ]
)

st.sidebar.divider()

token = st.sidebar.text_input(
    "WAQI API Token",
    type="password",
    help="Optional free token: https://aqicn.org/data-platform/token/"
)

st.sidebar.caption(
    "Open-Meteo live readings are also available without a token."
)


# --------------------------------------------------
# HEADER (changes with the selected page)
# --------------------------------------------------

HEADERS = {
    "Dashboard": "Pakistan air quality at a glance",
    "Live Monitoring": "Live readings by city",
    "Air Pollution": "Pollutant analysis from your dataset",
    "Health Risks": "What today’s air means for your health",
    "Precautions": "Simple steps to protect yourself",
    "Dataset": "Your uploaded dataset"
}

hero("EcoScenseAI", HEADERS[page])


# --------------------------------------------------
# CSV UPLOAD
# --------------------------------------------------

template = pd.DataFrame({
    "Province": [
        "Khyber Pakhtunkhwa",
        "Punjab",
        "Sindh",
        "Gilgit-Baltistan"
    ],
    "City": ["Haripur", "Lahore", "Karachi", "Gilgit"],
    "Date": ["2026-11-15"] * 4,
    "PM2.5": [35, 110, 80, 12],
    "PM10": [60, 180, 130, 25],
    "CO": [0.8, 1.5, 1.4, 0.4],
    "NO2": [18, 50, 45, 10],
    "SO2": [9, 20, 18, 5],
    "O3": [45, 80, 75, 30]
})

if "dataset" not in st.session_state:
    st.session_state.dataset = None

with st.expander("📂 Upload CSV Dataset / Download Template"):

    st.download_button(
        "Download CSV Template",
        template.to_csv(index=False),
        "EcoScenseAI_template.csv",
        "text/csv"
    )

    uploaded = st.file_uploader(
        "Upload pollution CSV",
        type=["csv"]
    )

    if uploaded is not None:

        try:
            incoming = pd.read_csv(uploaded)
            incoming.columns = incoming.columns.astype(str).str.strip()

            missing = [c for c in REQUIRED if c not in incoming.columns]

            if missing:
                st.error("Missing columns: " + ", ".join(missing))

            else:
                st.session_state.dataset = incoming.copy()
                st.success("CSV uploaded successfully!")

        except Exception as e:
            st.error(f"CSV error: {e}")


df = None

if st.session_state.dataset is not None:

    df = st.session_state.dataset.copy()

    df["Province"] = df["Province"].astype("string").str.strip()
    df["City"] = df["City"].astype("string").str.strip()
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")

    for column in POLLUTANTS:
        df[column] = pd.to_numeric(df[column], errors="coerce")

    df = df.dropna(subset=["Province", "City"])

    df = df[
        (df["Province"] != "") &
        (df["City"] != "")
    ]

    df["AQI"] = df["PM2.5"].apply(pm25_to_aqi)


# --------------------------------------------------
# DASHBOARD: LIVE NATIONAL OVERVIEW
# --------------------------------------------------

def dashboard_overview():

    section("Pakistan right now")

    try:
        with st.spinner("Loading live readings for all cities..."):
            live = fetch_all_cities()
    except Exception as e:
        st.warning(f"Live overview is unavailable: {e}")
        return

    live = live.dropna(subset=["AQI"])

    if live.empty:
        st.warning("No live readings were returned. Try again in a few minutes.")
        return

    worst = live.sort_values("AQI", ascending=False).iloc[0]
    best = live.sort_values("AQI").iloc[0]
    avg = live["AQI"].mean()

    k1, k2, k3, k4 = st.columns(4)

    k1.markdown(
        kpi("Average AQI", f"{avg:.0f}", aqi_status(avg), aqi_color(avg)),
        unsafe_allow_html=True
    )
    k2.markdown(
        kpi("Highest AQI", f"{worst['AQI']:.0f}", worst["City"], aqi_color(worst["AQI"])),
        unsafe_allow_html=True
    )
    k3.markdown(
        kpi("Lowest AQI", f"{best['AQI']:.0f}", best["City"], aqi_color(best["AQI"])),
        unsafe_allow_html=True
    )
    k4.markdown(
        kpi("Cities reporting", f"{len(live)}", f"of {len(CITIES)} tracked"),
        unsafe_allow_html=True
    )

    left, right = st.columns([3, 2])

    with left:

        section("Cities ranked by AQI")

        ranked = live.sort_values("AQI")

        fig = px.bar(
            ranked,
            x="AQI",
            y="City",
            orientation="h",
            color="Status",
            color_discrete_map=STATUS_COLORS,
            text="AQI",
            hover_data=["Province", "PM2.5", "PM10"]
        )

        fig.update_traces(texttemplate="%{text:.0f}", textposition="outside")

        fig.update_layout(
            template="plotly_white",
            height=max(420, 24 * len(ranked)),
            margin=dict(l=10, r=30, t=10, b=10),
            legend_title_text="",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)"
        )

        st.plotly_chart(fig, use_container_width=True)

    with right:

        section("Air quality mix")

        counts = live["Status"].value_counts().reset_index()
        counts.columns = ["Status", "Cities"]

        fig = px.pie(
            counts,
            names="Status",
            values="Cities",
            hole=0.6,
            color="Status",
            color_discrete_map=STATUS_COLORS
        )

        fig.update_traces(textinfo="value")

        fig.update_layout(
            height=330,
            margin=dict(l=10, r=10, t=10, b=10),
            legend=dict(orientation="h", y=-0.1),
            paper_bgcolor="rgba(0,0,0,0)"
        )

        st.plotly_chart(fig, use_container_width=True)

        section("Province average AQI")

        prov = (
            live.groupby("Province", as_index=False)["AQI"]
            .mean()
            .sort_values("AQI", ascending=False)
        )

        prov["Colour"] = prov["AQI"].apply(aqi_color)

        fig = go.Figure(
            go.Bar(
                x=prov["AQI"].round(0),
                y=prov["Province"],
                orientation="h",
                marker_color=prov["Colour"],
                text=prov["AQI"].round(0),
                textposition="outside"
            )
        )

        fig.update_layout(
            template="plotly_white",
            height=260,
            margin=dict(l=10, r=30, t=10, b=10),
            yaxis=dict(autorange="reversed"),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)"
        )

        st.plotly_chart(fig, use_container_width=True)

    with st.expander("See all city readings"):
        st.dataframe(
            live.sort_values("AQI", ascending=False),
            use_container_width=True,
            hide_index=True
        )

    st.caption(
        "AQI here is estimated from Open-Meteo PM2.5 (modelled grid data), "
        "not from official Pakistan monitoring stations."
    )


# --------------------------------------------------
# LIVE MAP
# --------------------------------------------------

ALL = "All Pakistan"

PROVINCE_ORDER = [
    "Khyber Pakhtunkhwa",
    "Punjab",
    "Sindh",
    "Balochistan",
    "Gilgit-Baltistan",
    "Islamabad Capital Territory",
    "Azad Jammu and Kashmir"
]


def province_cities(p):
    return [n for n, v in CITIES.items() if v[0] == p]


def province_center(p):
    names = province_cities(p)
    return (
        sum(CITIES[n][1] for n in names) / len(names),
        sum(CITIES[n][2] for n in names) / len(names)
    )


def province_avg(p, aqi_map):
    vals = [
        aqi_map[n] for n in province_cities(p)
        if aqi_map.get(n) is not None and not pd.isna(aqi_map.get(n))
    ]
    return sum(vals) / len(vals) if vals else None


def bubble_html(value, size, ring, font, name=None):
    color = aqi_color(value)
    label = f"{value:.0f}" if value is not None and not pd.isna(value) else "–"
    text_color = "#1b1b1b" if color == "#e5bd24" else "#ffffff"

    bubble = (
        f'<div style="width:{size}px;height:{size}px;border-radius:50%;'
        f'background:{color};color:{text_color};font-weight:800;'
        f'font-size:{font}px;display:flex;align-items:center;'
        f'justify-content:center;border:3px solid {ring};'
        f'box-shadow:0 2px 8px rgba(0,0,0,.35);">{label}</div>'
    )

    if not name:
        return bubble, label

    pill = (
        f'<div style="margin-top:4px;background:#0b3b3c;color:#fff;'
        f'font-weight:700;font-size:12px;padding:3px 10px;border-radius:999px;'
        f'white-space:nowrap;box-shadow:0 1px 4px rgba(0,0,0,.3);">{name}</div>'
    )

    wrapper = (
        f'<div style="width:170px;display:flex;flex-direction:column;'
        f'align-items:center;">{bubble}{pill}</div>'
    )

    return wrapper, label


def build_map(province, selected_city, aqi_map):

    fmap = folium.Map(
        location=[30.4, 70.0],
        zoom_start=5,
        tiles=None,
        control_scale=True
    )

    esri = "https://server.arcgisonline.com/ArcGIS/rest/services/"

    folium.TileLayer(
        tiles=esri + "Canvas/World_Light_Gray_Base/MapServer/tile/{z}/{y}/{x}",
        attr="Tiles © Esri",
        name="Light map",
        max_zoom=16
    ).add_to(fmap)

    folium.TileLayer(
        tiles="OpenStreetMap",
        name="Street map"
    ).add_to(fmap)

    folium.TileLayer(
        tiles=esri + "World_Imagery/MapServer/tile/{z}/{y}/{x}",
        attr="Tiles © Esri",
        name="Satellite",
        max_zoom=18
    ).add_to(fmap)

    folium.TileLayer(
        tiles=esri + "Canvas/World_Light_Gray_Reference/MapServer/tile/{z}/{y}/{x}",
        attr="Tiles © Esri",
        name="Place labels",
        overlay=True,
        max_zoom=16
    ).add_to(fmap)

    if province == ALL:

        # One bubble per province
        for p in PROVINCE_ORDER:

            lat, lon = province_center(p)
            avg = province_avg(p, aqi_map)
            html, label = bubble_html(avg, 54, "#ffffff", 16, name=p)

            folium.Marker(
                [lat, lon],
                tooltip=(
                    f"{p} — average AQI {label} "
                    f"({len(province_cities(p))} cities). Click to open."
                ),
                popup=p,
                icon=folium.DivIcon(
                    html=html,
                    icon_size=(170, 80),
                    icon_anchor=(85, 27)
                )
            ).add_to(fmap)

    else:

        names = province_cities(province)

        if len(names) == 1:
            _, la, lo = CITIES[names[0]]
            fmap.location = [la, lo]
            fmap.options["zoom"] = 9
        else:
            lats = [CITIES[n][1] for n in names]
            lons = [CITIES[n][2] for n in names]
            fmap.fit_bounds(
                [[min(lats), min(lons)], [max(lats), max(lons)]],
                padding=(60, 60)
            )

        for name in names:

            _, city_lat, city_lon = CITIES[name]
            value = aqi_map.get(name)
            is_sel = name == selected_city
            size = 48 if is_sel else 38
            ring = "#0b3b3c" if is_sel else "#ffffff"

            html, label = bubble_html(
                value, size, ring, 14 if is_sel else 12, name=name
            )

            folium.Marker(
                [city_lat, city_lon],
                tooltip=f"{name} — AQI {label} ({aqi_status(value)})",
                popup=name,
                icon=folium.DivIcon(
                    html=html,
                    icon_size=(170, size + 26),
                    icon_anchor=(85, size // 2)
                ),
                z_index_offset=1000 if is_sel else 0
            ).add_to(fmap)

    legend_items = [
        ("Good", "#00a86b"),
        ("Moderate", "#e5bd24"),
        ("Sensitive", "#f28c28"),
        ("Unhealthy", "#e34242"),
        ("Very unhealthy", "#8b4aa8"),
        ("Hazardous", "#7e0023")
    ]

    rows = "".join(
        f'<div style="display:flex;align-items:center;gap:8px;margin:3px 0;">'
        f'<span style="width:12px;height:12px;border-radius:50%;background:{c};display:inline-block;"></span>'
        f'<span>{t}</span></div>'
        for t, c in legend_items
    )

    legend = (
        '<div style="position:fixed;bottom:24px;left:18px;z-index:9999;'
        'background:rgba(255,255,255,.95);padding:10px 14px;border-radius:12px;'
        'font-family:sans-serif;font-size:12px;color:#0b3b3c;'
        'box-shadow:0 2px 8px rgba(0,0,0,.25);">'
        '<b>AQI</b>' + rows + '</div>'
    )

    fmap.get_root().html.add_child(folium.Element(legend))

    folium.LayerControl(position="topright", collapsed=True).add_to(fmap)

    return fmap


def live_page():

    # Map clicks store their choice in "pending_*"; it is applied here,
    # BEFORE the widgets are created (Streamlit forbids changing a widget
    # value after it has been created).
    if "live_province_selector" not in st.session_state:
        st.session_state.live_province_selector = ALL

    if "pending_province" in st.session_state:
        st.session_state.live_province_selector = st.session_state.pop("pending_province")

    if "pending_city" in st.session_state:
        st.session_state.live_city_selector = st.session_state.pop("pending_city")

    province = st.radio(
        "Choose a province",
        [ALL] + PROVINCE_ORDER,
        key="live_province_selector",
        horizontal=True
    )

    city = None

    if province != ALL:

        options = province_cities(province)

        if st.session_state.get("live_city_selector") not in options:
            st.session_state.live_city_selector = options[0]

        city = st.selectbox(
            f"Select a city in {province}",
            options,
            key="live_city_selector"
        )

    # AQI for every city so the markers show real numbers
    aqi_map = {}

    try:
        all_live = fetch_all_cities()
        aqi_map = {
            r["City"]: (None if pd.isna(r["AQI"]) else float(r["AQI"]))
            for _, r in all_live.iterrows()
        }
    except Exception:
        st.caption("Marker colours are unavailable right now; showing locations only.")

    fmap = build_map(province, city, aqi_map)

    result = st_folium(
        fmap,
        width=1100,
        height=520,
        returned_objects=["last_object_clicked"],
        key=f"pakistan_live_map_{province}"
    )

    click = result.get("last_object_clicked") if result else None

    if click and click.get("lat") is not None and click.get("lng") is not None:

        if province == ALL:
            candidates = {p: province_center(p) for p in PROVINCE_ORDER}
        else:
            candidates = {n: (CITIES[n][1], CITIES[n][2]) for n in province_cities(province)}

        nearest = min(
            candidates,
            key=lambda n:
                (candidates[n][0] - click["lat"]) ** 2 +
                (candidates[n][1] - click["lng"]) ** 2
        )

        distance = (
            (candidates[nearest][0] - click["lat"]) ** 2 +
            (candidates[nearest][1] - click["lng"]) ** 2
        )

        if distance < 0.03:

            if province == ALL:
                st.session_state.pending_province = nearest
                st.rerun()

            elif nearest != city:
                st.session_state.pending_city = nearest
                st.rerun()

    # ----- Overview: no province chosen yet -----
    if province == ALL:

        st.caption(
            "Each bubble is a province with its average AQI. "
            "Click a province (or pick one above) to see its cities."
        )

        section("Provinces at a glance")

        for start in range(0, len(PROVINCE_ORDER), 4):
            cols = st.columns(4)
            for col, p in zip(cols, PROVINCE_ORDER[start:start + 4]):
                avg = province_avg(p, aqi_map)
                col.markdown(
                    kpi(
                        p,
                        f"{avg:.0f}" if avg is not None else "N/A",
                        f"{len(province_cities(p))} cities · {aqi_status(avg)}",
                        aqi_color(avg)
                    ),
                    unsafe_allow_html=True
                )

        st.info("Select a province to open its cities and live readings.")
        return

    # ----- Province view -----
    st.caption(
        f"Showing the cities of {province}. Click a city bubble or use the "
        "dropdown to see its full details below."
    )

    prov_rows = [
        {"City": n, "AQI": aqi_map.get(n)}
        for n in province_cities(province)
        if aqi_map.get(n) is not None
    ]

    if len(prov_rows) > 1:

        section(f"Cities in {province}")

        pdf = pd.DataFrame(prov_rows).sort_values("AQI")

        fig = go.Figure(
            go.Bar(
                x=pdf["AQI"].round(0),
                y=pdf["City"],
                orientation="h",
                marker_color=[aqi_color(v) for v in pdf["AQI"]],
                text=pdf["AQI"].round(0),
                textposition="outside"
            )
        )

        fig.update_layout(
            template="plotly_white",
            height=max(160, 46 * len(pdf)),
            margin=dict(l=10, r=30, t=10, b=10),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)"
        )

        st.plotly_chart(fig, use_container_width=True)

    province, lat, lon = CITIES[city]

    col1, col2 = st.columns([1, 3])
    with col1:
        if st.button("🔄 Refresh live readings"):
            fetch.clear()
            fetch_all_cities.clear()
            st.rerun()

    with col2:
        st.caption(
            "Provider update times and data availability may vary."
        )

    with st.spinner(f"Loading live data for {city}..."):
        op, wa, errors = fetch(lat, lon, token)

    # AQI calculation
    waqi_value = waqi_aqi(wa)
    pm25_value = val(op, "pm2_5")

    if waqi_value is not None:
        aqi = waqi_value
        source = "WAQI nearby monitoring station"

    elif pm25_value is not None:
        aqi = pm25_to_aqi(pm25_value)
        source = "Estimated AQI from Open-Meteo PM2.5"

    else:
        aqi = None
        source = "Unavailable"

    color = aqi_color(aqi)

    left, right = st.columns([1, 2])

    with left:

        big = f"{aqi:.0f}" if aqi is not None else "N/A"

        st.markdown(
            f'<div class="city-card">'
            f'<div class="name">{city}</div>'
            f'<div class="prov">{province}</div>'
            f'<span class="badge" style="background:{color}">{aqi_status(aqi)}</span>'
            f'<div class="big" style="color:{color}">{big}</div>'
            f'<div class="prov" style="margin:0">Current AQI · {source}</div>'
            f'</div>',
            unsafe_allow_html=True
        )

    with right:
        if aqi is not None:
            st.plotly_chart(
                gauge(aqi),
                use_container_width=True
            )
        else:
            st.warning("No reading is available for the AQI gauge.")

    readings = {
        "PM2.5": val(op, "pm2_5"),
        "PM10": val(op, "pm10"),
        "CO": val(op, "carbon_monoxide"),
        "NO2": val(op, "nitrogen_dioxide"),
        "SO2": val(op, "sulphur_dioxide"),
        "O3": val(op, "ozone")
    }

    section("Pollutant readings")

    cols = st.columns(6)

    for i, (name, value) in enumerate(readings.items()):
        with cols[i]:
            st.metric(name, fmt(value, "µg/m³"))

    rows = [
        {"Pollutant": key, "Concentration (µg/m³)": value}
        for key, value in readings.items()
        if value is not None
    ]

    if rows:

        chart = pd.DataFrame(rows).sort_values(
            "Concentration (µg/m³)"
        )

        fig = px.bar(
            chart,
            x="Concentration (µg/m³)",
            y="Pollutant",
            orientation="h",
            color="Pollutant",
            text_auto=".2f",
            title="Pollutant concentrations"
        )

        fig.update_layout(
            template="plotly_white",
            height=380,
            showlegend=False
        )

        st.plotly_chart(fig, use_container_width=True)

        st.caption(
            "Health limits differ for each pollutant; "
            "do not treat bar length as a direct ranking of danger."
        )

    else:
        st.warning(
            "Pollutant readings are currently unavailable from the data provider."
        )

    section("AQI provider comparison")

    st.dataframe(
        pd.DataFrame([
            {
                "Provider": "WAQI",
                "AQI": waqi_value,
                "Data type": "Nearby station, if available"
            },
            {
                "Provider": "Open-Meteo",
                "AQI": (
                    pm25_to_aqi(pm25_value)
                    if pm25_value is not None else None
                ),
                "Data type": "Estimated from PM2.5"
            }
        ]),
        use_container_width=True,
        hide_index=True
    )

    if wa:
        station = wa.get("city", {})
        time_info = wa.get("time", {})

        st.write(
            "WAQI station:",
            station.get("name", "Not provided")
        )

        st.write(
            "WAQI update:",
            time_info.get("s", "Not provided")
        )

        if station.get("url"):
            st.markdown(
                f"[Open WAQI station page]({station['url']})"
            )

    if op:
        st.write(
            "Open-Meteo update:",
            op.get("time", "Not provided")
        )

    if errors:
        with st.expander("Data source details / errors"):
            for error in errors:
                st.write("• " + error)

    if op is None and wa is None:
        st.error(
            "Live data is unavailable. Check your internet connection or token, then refresh."
        )

    section("🩺 Health recommendation")

    if aqi is None:
        st.info(guidance(None))

    elif aqi <= 50:
        st.success(guidance(aqi))

    elif aqi <= 100:
        st.info(guidance(aqi))

    elif aqi <= 150:
        st.warning(guidance(aqi))

    else:
        st.error(guidance(aqi))

    # Selected city current snapshot CSV
    snapshot = {
        "Timestamp_UTC": datetime.now(timezone.utc).strftime(
            "%Y-%m-%d %H:%M:%S"
        ),
        "City": city,
        "Province": province,
        "AQI": aqi,
        "AQI_Category": aqi_status(aqi),
        "AQI_Source": source,
        "WAQI_AQI": waqi_value,
        "OpenMeteo_Estimated_AQI": (
            pm25_to_aqi(pm25_value)
            if pm25_value is not None else None
        ),
        "PM2.5_ug_m3": readings["PM2.5"],
        "PM10_ug_m3": readings["PM10"],
        "CO_ug_m3": readings["CO"],
        "NO2_ug_m3": readings["NO2"],
        "SO2_ug_m3": readings["SO2"],
        "O3_ug_m3": readings["O3"],
        "WAQI_Station": (
            wa.get("city", {}).get("name") if wa else None
        ),
        "OpenMeteo_Time": (
            op.get("time") if op else None
        ),
        "Note": "Current snapshot, not historical records"
    }

    section("Download selected city's readings")

    st.download_button(
        f"⬇️ Download {city} current data (CSV)",
        pd.DataFrame([snapshot]).to_csv(index=False),
        f"{city}_air_quality_snapshot.csv",
        "text/csv",
        use_container_width=True
    )

    st.caption(
        "This is a current snapshot. A historical record will only be created "
        "if you continue saving snapshots."
    )

    st.caption(
        "WAQI may provide nearby station data; Open-Meteo provides a modelled "
        "grid estimate. The sensor is not guaranteed to be inside the city."
    )


# --------------------------------------------------
# PAGE ROUTING
# --------------------------------------------------

if page == "Dashboard":

    dashboard_overview()

    section("Your uploaded dataset")


if page == "Live Monitoring":

    live_page()


elif page == "Health Risks":

    city = st.selectbox(
        "Select city for live health guidance",
        list(CITIES),
        key="health_city"
    )

    province, lat, lon = CITIES[city]

    with st.spinner("Checking the current AQI..."):
        op, wa, errors = fetch(lat, lon, token)

    aqi = waqi_aqi(wa)

    if aqi is None:
        pm25_value = val(op, "pm2_5")
        aqi = (
            pm25_to_aqi(pm25_value)
            if pm25_value is not None else None
        )

    health_page(aqi, city)

    if errors:
        with st.expander("Data source details"):
            for error in errors:
                st.write("• " + error)


elif page == "Precautions":

    st.header("🛡️ Health Precautions")

    person = st.selectbox(
        "Select your situation",
        [
            "General public",
            "Child",
            "Older adult",
            "Asthma / breathing problem",
            "Heart condition",
            "Outdoor worker"
        ]
    )

    advice = {
        "General public": [
            "Reduce outdoor running and strenuous exercise when AQI is high.",
            "Stay away from traffic fumes and burning waste.",
            "Check official air-quality alerts."
        ],

        "Child": [
            "Reduce outdoor games during periods of high pollution.",
            "Check local alerts before outdoor school activities.",
            "Tell a guardian if coughing or breathing problems occur."
        ],

        "Older adult": [
            "Reduce unnecessary outdoor trips during periods of high pollution.",
            "Seek medical advice if symptoms get worse.",
            "Use prescribed medicines according to your doctor’s plan."
        ],

        "Asthma / breathing problem": [
            "Keep your prescribed inhaler and action plan with you.",
            "Avoid outdoor exercise during periods of high pollution.",
            "Contact a doctor if symptoms get worse."
        ],

        "Heart condition": [
            "Reduce strenuous activity during periods of high pollution.",
            "Follow your doctor’s advice.",
            "Seek urgent help for chest pain or severe shortness of breath."
        ],

        "Outdoor worker": [
            "If possible, schedule strenuous work outside high-pollution hours.",
            "Take breaks in a clean indoor area.",
            "Follow workplace safety guidance."
        ]
    }

    for item in advice[person]:
        st.write("• " + item)

    st.caption(
        "This is general educational guidance only; for medical advice, "
        "contact a healthcare professional."
    )


elif page in ["Dashboard", "Air Pollution", "Dataset"]:

    if df is None:

        st.info(
            "Upload a CSV to use the historical dashboard. "
            "Live Monitoring and Health Risks also work without a CSV."
        )

    elif df.empty:

        st.error("No valid city or province records were found in the CSV.")

    else:

        avg_aqi = df["AQI"].mean()
        avg_pm = df["PM2.5"].mean()

        if page in ["Dashboard", "Air Pollution"]:

            a, b, c, d = st.columns(4)

            a.markdown(
                kpi(
                    "Average AQI",
                    f"{avg_aqi:.0f}" if pd.notna(avg_aqi) else "N/A",
                    aqi_status(avg_aqi),
                    aqi_color(avg_aqi)
                ),
                unsafe_allow_html=True
            )

            b.markdown(
                kpi(
                    "PM2.5 average",
                    f"{avg_pm:.1f}" if pd.notna(avg_pm) else "N/A",
                    "µg/m³"
                ),
                unsafe_allow_html=True
            )

            c.markdown(
                kpi("Cities monitored", f'{df["City"].nunique()}', "in your dataset"),
                unsafe_allow_html=True
            )

            d.markdown(
                kpi("Data points", f"{len(df)}", "rows after cleaning"),
                unsafe_allow_html=True
            )

            st.caption(
                "CSV AQI is estimated from PM2.5; it is not the official Pakistan AQI."
            )

            section("Filter & analyse")

            f1, f2, f3 = st.columns(3)

            provinces = ["All"] + sorted(
                df["Province"].dropna().unique().tolist()
            )

            with f1:
                province = st.selectbox("Province", provinces)

            base = df if province == "All" else df[df["Province"] == province]

            cities = ["All"] + sorted(
                base["City"].dropna().unique().tolist()
            )

            with f2:
                city = st.selectbox("City", cities)

            with f3:
                pollutant = st.selectbox("Pollutant", POLLUTANTS)

            filtered = base if city == "All" else base[base["City"] == city]

            if filtered.empty:

                st.warning("No data was found for the selected filters.")

            elif page == "Dashboard":

                tab1, tab2 = st.tabs(
                    ["Time series", "Distribution"]
                )

                with tab1:

                    st.subheader("Pollution trends over time")

                    dated = filtered.dropna(
                        subset=["Date"]
                    ).sort_values("Date")

                    fig = go.Figure()

                    for p in POLLUTANTS:

                        part = dated.dropna(subset=[p])

                        if not part.empty:

                            grouped = part.groupby(
                                "Date",
                                as_index=False
                            )[p].mean()

                            fig.add_trace(
                                go.Scatter(
                                    x=grouped["Date"],
                                    y=grouped[p],
                                    mode="lines+markers",
                                    name=p
                                )
                            )

                    aqi_data = dated.dropna(subset=["AQI"])

                    if not aqi_data.empty:

                        grouped = aqi_data.groupby(
                            "Date",
                            as_index=False
                        )["AQI"].mean()

                        fig.add_trace(
                            go.Scatter(
                                x=grouped["Date"],
                                y=grouped["AQI"],
                                mode="lines+markers",
                                name="Estimated AQI",
                                line=dict(color="#e45b5b", width=3)
                            )
                        )

                    if fig.data:

                        fig.update_layout(
                            template="plotly_white",
                            height=430,
                            hovermode="x unified"
                        )

                        st.plotly_chart(
                            fig,
                            use_container_width=True
                        )

                    else:
                        st.info("No dated readings are available.")

                    if st.button("Generate 3-day trend estimate"):

                        part = filtered.dropna(
                            subset=["Date", pollutant]
                        )

                        daily = part.groupby(
                            "Date",
                            as_index=False
                        )[pollutant].mean()

                        if len(daily) < 3:

                            st.warning(
                                "At least 3 different dates are required."
                            )

                        else:

                            x = (
                                daily["Date"] - daily["Date"].min()
                            ).dt.days.to_numpy(float)

                            y = daily[pollutant].to_numpy(float)

                            slope, intercept = np.polyfit(x, y, 1)

                            dates = pd.date_range(
                                daily["Date"].max() + pd.Timedelta(days=1),
                                periods=3
                            )

                            future_x = (
                                dates - daily["Date"].min()
                            ).days.to_numpy(float)

                            values = np.maximum(
                                0,
                                slope * future_x + intercept
                            )

                            prediction = pd.DataFrame({
                                "Date": dates,
                                "Predicted " + pollutant: values.round(2)
                            })

                            st.dataframe(
                                prediction,
                                use_container_width=True,
                                hide_index=True
                            )

                            st.caption(
                                "This is a simple trend estimate, not a guaranteed forecast."
                            )

                with tab2:

                    part = filtered.dropna(subset=[pollutant])

                    if not part.empty:

                        if city == "All":

                            fig = px.box(
                                part,
                                x="City",
                                y=pollutant,
                                color="City",
                                points="all"
                            )

                        else:

                            fig = px.histogram(
                                part,
                                x=pollutant,
                                nbins=20
                            )

                        fig.update_layout(
                            template="plotly_white",
                            height=420
                        )

                        st.plotly_chart(
                            fig,
                            use_container_width=True
                        )

                    else:
                        st.info("No pollutant values were found.")

                section("Latest pollution records")

                latest = (
                    filtered.sort_values("Date")
                    .groupby(
                        ["Province", "City"],
                        as_index=False
                    )
                    .tail(1)
                )

                st.dataframe(
                    latest,
                    use_container_width=True,
                    hide_index=True
                )

            else:

                st.header("Air Pollution Analysis")

                st.dataframe(
                    filtered,
                    use_container_width=True,
                    hide_index=True
                )

                summary = (
                    filtered[POLLUTANTS]
                    .mean()
                    .dropna()
                    .rename_axis("Pollutant")
                    .reset_index(name="Average level")
                )

                if not summary.empty:

                    fig = px.bar(
                        summary,
                        x="Average level",
                        y="Pollutant",
                        orientation="h",
                        color="Pollutant",
                        text_auto=".2f"
                    )

                    fig.update_layout(
                        template="plotly_white",
                        height=390,
                        showlegend=False
                    )

                    st.plotly_chart(
                        fig,
                        use_container_width=True
                    )

                    st.caption(
                        "Each pollutant has a different health standard; "
                        "do not treat the bar as a direct ranking of danger."
                    )

        else:

            st.header("Uploaded Dataset")

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

            st.download_button(
                "Download cleaned dataset",
                df.to_csv(index=False),
                "EcoScenseAI_dataset.csv",
                "text/csv"
            )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "EcoScenseAI | BS Data Science | University of Haripur"
)

st.caption(
    "Educational air-quality monitoring project. "
    "Not a medical diagnosis system."
)
