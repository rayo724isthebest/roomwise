from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

# Keep this path aligned with DATA_FILE in config.py.
DATA_FILE = Path("data/energy_readings.csv")

# Palette (single source of truth for CSS + chart)
BG = "#0b1220"
PANEL = "#121f32"
BORDER = "#2d4263"
TEXT = "#eef3fa"
TEXT_SOFT = "#c5d3e6"
TEXT_MUTED = "#9fb0c7"
ACCENT = "#5eead4"
ACCENT_2 = "#60a5fa"
WARN = "#fbbf24"
DANGER = "#f87171"

def stretch():
    """Full-width kwargs that work on both old and new Streamlit versions."""
    try:
        major, minor = (int(x) for x in st.__version__.split(".")[:2])
    except ValueError:
        major, minor = 1, 0
    return {"width": "stretch"} if (major, minor) >= (1, 50) else {"use_container_width": True}


st.set_page_config(
    page_title="Smart Campus | Energy Monitor",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------- Styling ----------
st.markdown(
    f"""
    <style>
      @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap');

      html, body, [class*="css"] {{ font-family: 'DM Sans', sans-serif; }}
      .stApp {{
        background: radial-gradient(1200px 600px at 85% -10%, #15304a 0%, {BG} 55%);
        color: {TEXT};
      }}
      .block-container {{ padding-top: 2.2rem; max-width: 1280px; }}

      /* Readable text everywhere */
      .stApp p, .stApp li, .stApp label, .stApp span {{ color: {TEXT_SOFT}; }}
      h1, h2, h3, h4 {{ font-family: 'Space Grotesk', sans-serif !important; color: {TEXT} !important; }}
      strong, b {{ color: {TEXT}; }}
      [data-testid="stCaptionContainer"], .stCaption {{ color: {TEXT_MUTED} !important; opacity: 1 !important; }}

      /* Sidebar */
      [data-testid="stSidebar"] {{ background: #0f1a2c; border-right: 1px solid {BORDER}; }}
      [data-testid="stSidebar"] * {{ color: {TEXT_SOFT}; }}
      [data-testid="stSidebar"] h3 {{ letter-spacing: .04em; }}
      [data-testid="stSidebar"] code {{
        background: #1b3550; color: {ACCENT} !important; border-radius: 6px; padding: .1rem .4rem;
      }}
      [data-testid="stSidebar"] hr {{ border-color: {BORDER}; }}
      [data-testid="stHeader"] {{ background: rgba(11,18,32,0.85); backdrop-filter: blur(6px); }}

      /* Select box: dark instead of white */
      div[data-baseweb="select"] > div {{
        background: #16263d !important; border: 1px solid #3b5679 !important; border-radius: 10px !important;
      }}
      div[data-baseweb="select"] * {{ color: {TEXT} !important; }}
      div[data-baseweb="select"] svg {{ fill: {TEXT_SOFT} !important; }}
      div[data-baseweb="popover"] ul, ul[role="listbox"] {{ background: #16263d !important; }}
      li[role="option"] {{ color: {TEXT} !important; }}
      li[role="option"]:hover, li[aria-selected="true"] {{ background: #223a58 !important; }}

      /* Hero */
      .hero {{
        padding: 1.5rem 1.7rem; border: 1px solid {BORDER}; border-radius: 20px;
        background: linear-gradient(120deg, #17314d 0%, #112238 55%, #123238 100%);
        box-shadow: 0 10px 30px rgba(0,0,0,.35); margin-bottom: 1.2rem;
      }}
      .eyebrow {{ color: {ACCENT}; font-size: .74rem; font-weight: 700; letter-spacing: .18em; }}
      .hero-title {{ font-family: 'Space Grotesk',sans-serif; font-size: 2.2rem; font-weight: 700; margin: .3rem 0; color: #fff; }}
      .hero-sub {{ color: {TEXT_SOFT}; font-size: .98rem; }}

      /* Metric cards */
      .metric-card {{
        background: linear-gradient(180deg, #16263c 0%, {PANEL} 100%);
        border: 1px solid {BORDER}; border-radius: 16px; padding: 1.05rem 1.15rem; min-height: 124px;
        box-shadow: 0 6px 18px rgba(0,0,0,.28); position: relative; overflow: hidden;
      }}
      .metric-card::before {{
        content: ""; position: absolute; left: 0; top: 0; bottom: 0; width: 4px; background: var(--accent, {ACCENT_2});
      }}
      .metric-label {{ color: {TEXT_MUTED}; font-size: .76rem; font-weight: 700; letter-spacing: .1em; }}
      .metric-value {{
        color: #fff; font-family: 'Space Grotesk',sans-serif; font-weight: 700; margin-top: .4rem;
        font-size: clamp(1.35rem, 2.1vw, 1.9rem); line-height: 1.15; white-space: nowrap;
      }}
      .metric-help {{ color: {TEXT_MUTED}; font-size: .78rem; margin-top: .3rem; }}

      .section-label {{
        color: {TEXT_MUTED}; text-transform: uppercase; letter-spacing: .14em;
        font-size: .76rem; font-weight: 700; margin: .6rem 0 .6rem;
      }}

      /* Status banner */
      .status-box {{ padding: 1rem 1.2rem; border-radius: 14px; border: 1px solid {BORDER}; background: #15253b; margin-bottom: .4rem; }}
      .status-good {{ border-color: #2dd4bf; background: #0f2f33; }}
      .status-warn {{ border-color: {WARN}; background: #3b2d10; }}
      .status-title {{ font-weight: 700; color: #fff; font-size: 1.02rem; }}
      .status-warn .status-title {{ color: #ffe19a; }}
      .status-good .status-title {{ color: #99f6e4; }}
      .status-copy {{ color: {TEXT_SOFT}; font-size: .9rem; margin-top: .25rem; }}

      /* Panels */
      .panel {{ background: {PANEL}; border: 1px solid {BORDER}; border-radius: 16px; padding: 1rem 1.2rem; }}
      .detail-row {{ display:flex; justify-content:space-between; gap:1rem; padding:.55rem 0; border-bottom:1px solid #223653; }}
      .detail-row:last-child {{ border-bottom: none; }}
      .detail-k {{ color: {TEXT_MUTED}; font-size: .85rem; }}
      .detail-v {{ color: {TEXT}; font-weight: 600; font-size: .9rem; text-align: right; }}

      /* Tables, buttons */
      div[data-testid="stDataFrame"] {{ border: 1px solid {BORDER}; border-radius: 12px; overflow: hidden; }}
      .small-note {{ color: {TEXT_MUTED}; font-size: .8rem; line-height: 1.5; margin-top: 1rem; }}
      div.stButton > button, div.stDownloadButton > button {{
        border-radius: 10px; border: 1px solid #4a6c94; background: #1f4068; color: #fff !important; font-weight: 600;
      }}
      div.stButton > button:hover, div.stDownloadButton > button:hover {{ border-color: {ACCENT}; background: #25507f; }}
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------- Sidebar ----------
with st.sidebar:
    st.markdown("### ⚡ SMART CAMPUS")
    st.caption("ENERGY INTELLIGENCE PLATFORM")
    st.divider()
    st.markdown("**Dashboard controls**")
    if st.button("↻ Refresh readings", **stretch()):
        st.rerun()
    show_rows = st.selectbox("Recent readings to display", [10, 20, 50, 100], index=1)
    st.divider()
    st.markdown("**System information**")
    st.caption(f"Data file: `{DATA_FILE}`")
    st.caption("Current build: software prototype")
    st.caption("Hardware connection: handled by the data-collection program")

# ---------- Header ----------
st.markdown(
    """
    <div class="hero">
      <div class="eyebrow">CAMPUS ENERGY • LIVE MONITORING</div>
      <div class="hero-title">Energy Monitor</div>
      <div class="hero-sub">Track room activity, electricity usage, and possible energy waste from one place.</div>
    </div>
    """,
    unsafe_allow_html=True,
)

if not DATA_FILE.exists():
    st.info("No readings found yet. Start the data collector with `python3 main.py`, then refresh this dashboard.")
    st.stop()

try:
    df = pd.read_csv(DATA_FILE)
except (pd.errors.EmptyDataError, OSError) as exc:
    st.error(f"Could not read the readings file: {exc}")
    st.stop()

if df.empty:
    st.info("The readings file is empty. Start `python3 main.py` to generate readings, then refresh.")
    st.stop()

required = ["timestamp", "power_w", "total_energy_kwh", "estimated_cost", "occupied", "status"]
missing = [column for column in required if column not in df.columns]
if missing:
    st.error("Your CSV is missing these expected columns: " + ", ".join(missing))
    st.caption("Use the data_logger.py and main.py supplied with this project, or check that the dashboard is reading the correct CSV file.")
    st.stop()

# Normalize values for display and charting.
df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
for col in ["power_w", "total_energy_kwh", "estimated_cost", "voltage_v", "current_ma"]:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")
df = df.dropna(subset=["timestamp"]).sort_values("timestamp")
if df.empty:
    st.warning("The readings file has no valid timestamps yet.")
    st.stop()

latest = df.iloc[-1]
source = str(latest.get("source", "unknown")).strip().upper()
status = str(latest.get("status", "UNKNOWN")).strip().upper()
occupied = latest.get("occupied", None)

# ---------- Status strip ----------
if status == "POTENTIAL ENERGY WASTE":
    st.markdown(
        '<div class="status-box status-warn"><div class="status-title">⚠ Potential energy waste detected</div><div class="status-copy">The room is estimated to be vacant while power remains above the configured threshold. Check whether the device should be on.</div></div>',
        unsafe_allow_html=True,
    )
else:
    st.markdown(
        f'<div class="status-box status-good"><div class="status-title">✓ System status: {status.title()}</div><div class="status-copy">No potential-waste condition is currently being reported by the detector.</div></div>',
        unsafe_allow_html=True,
    )

st.markdown('<div class="section-label">Current snapshot</div>', unsafe_allow_html=True)


# Occupancy label handles bools, strings, and unknown values.
def occupancy_text(value):
    if pd.isna(value):
        return "Unknown"
    if isinstance(value, str):
        v = value.strip().lower()
        if v in ("true", "1", "yes", "occupied"):
            return "Occupied"
        if v in ("false", "0", "no", "vacant"):
            return "Vacant"
        return value.title()
    return "Occupied" if bool(value) else "Vacant"


power = float(latest["power_w"]) if pd.notna(latest["power_w"]) else 0.0
energy = float(latest["total_energy_kwh"]) if pd.notna(latest["total_energy_kwh"]) else 0.0
cost = float(latest["estimated_cost"]) if pd.notna(latest["estimated_cost"]) else 0.0
occupancy = occupancy_text(occupied)

m1, m2, m3, m4 = st.columns(4)
metrics = [
    (m1, "CURRENT POWER", f"{power:.2f} W", "Latest sensor reading", ACCENT_2),
    (m2, "TOTAL ENERGY", f"{energy:.6f} kWh", "Accumulated since collector started", ACCENT),
    (m3, "ESTIMATED COST", f"${cost:.4f}", "Based on configured electricity rate", "#a78bfa"),
    (m4, "ROOM ACTIVITY", occupancy, "Estimated from recent motion", WARN if occupancy.startswith("Vacant") else ACCENT),
]
for col, label, value, help_text, accent in metrics:
    with col:
        st.markdown(
            f'<div class="metric-card" style="--accent:{accent}"><div class="metric-label">{label}</div><div class="metric-value">{value}</div><div class="metric-help">{help_text}</div></div>',
            unsafe_allow_html=True,
        )

st.write("")

# ---------- Charts ----------
left, right = st.columns([1.65, 1])

with left:
    st.markdown('<div class="section-label">Power consumption over time</div>', unsafe_allow_html=True)

    chart_df = df[["timestamp", "power_w", "status"]].dropna(subset=["power_w"]).copy()
    chart_df["is_waste"] = chart_df["status"].astype(str).str.upper().eq("POTENTIAL ENERGY WASTE")
    chart_df["Reading"] = chart_df["timestamp"].dt.strftime("%b %d, %I:%M:%S %p")

    # Keep the chart responsive on long logs: show the most recent 500 readings.
    chart_df = chart_df.tail(500)

    # Y axis always starts at 0 and has headroom, so no negative/odd ticks.
    y_max = float(chart_df["power_w"].max()) if not chart_df.empty else 1.0
    y_top = max(y_max * 1.25, 1.0)

    base = alt.Chart(chart_df).encode(
        x=alt.X(
            "timestamp:T",
            title="Time",
            axis=alt.Axis(format="%I:%M:%S %p", labelAngle=-30, tickCount=6, grid=False),
        ),
        y=alt.Y(
            "power_w:Q",
            title="Power (W)",
            scale=alt.Scale(domain=[0, y_top], nice=True, zero=True),
            axis=alt.Axis(tickCount=6, format=".1f"),
        ),
        tooltip=[
            alt.Tooltip("Reading:N", title="Time"),
            alt.Tooltip("power_w:Q", title="Power (W)", format=".2f"),
            alt.Tooltip("status:N", title="Status"),
        ],
    )

    area = base.mark_area(
        line=False,
        interpolate="monotone",
        color=alt.Gradient(
            gradient="linear",
            stops=[
                alt.GradientStop(color="rgba(96,165,250,0.45)", offset=0),
                alt.GradientStop(color="rgba(96,165,250,0.02)", offset=1),
            ],
            x1=1, x2=1, y1=1, y2=0,
        ),
    )
    line = base.mark_line(interpolate="monotone", color=ACCENT_2, strokeWidth=2.5)
    points = base.mark_circle(color=ACCENT_2, size=55, opacity=0.95)
    waste_points = (
        base.transform_filter(alt.datum.is_waste == True)  # noqa: E712
        .mark_point(color=DANGER, size=110, filled=True, shape="diamond")
    )

    chart = (
        (area + line + points + waste_points)
        .properties(height=320, background=PANEL, padding={"left": 8, "right": 16, "top": 12, "bottom": 8})
        .configure_view(stroke=BORDER, cornerRadius=12)
        .configure_axis(
            labelColor=TEXT_SOFT,
            titleColor=TEXT,
            labelFontSize=12,
            titleFontSize=12,
            domainColor=BORDER,
            tickColor=BORDER,
            gridColor="#223653",
        )
        .configure_title(color=TEXT)
    )
    st.altair_chart(chart, theme=None, **stretch())

    if len(chart_df) == 1:
        st.caption("Only one reading so far — the line will appear once the collector logs more data.")
    elif chart_df["is_waste"].any():
        st.caption("Red diamonds mark readings flagged as potential energy waste.")

with right:
    st.markdown('<div class="section-label">Room and sensor details</div>', unsafe_allow_html=True)

    rows = [
        ("Latest update", latest["timestamp"].strftime("%b %d, %Y · %I:%M:%S %p")),
        ("Data source", source.title()),
    ]
    if "motion_detected" in df.columns:
        rows.append(("Motion detected", str(latest["motion_detected"]).title()))
    if "voltage_v" in df.columns and pd.notna(latest.get("voltage_v")):
        rows.append(("Voltage", f"{float(latest['voltage_v']):.2f} V"))
    if "current_ma" in df.columns and pd.notna(latest.get("current_ma")):
        rows.append(("Current", f"{float(latest['current_ma']):.1f} mA"))
    rows.append(("Readings collected", f"{len(df):,}"))

    html_rows = "".join(
        f'<div class="detail-row"><span class="detail-k">{k}</span><span class="detail-v">{v}</span></div>'
        for k, v in rows
    )
    st.markdown(f'<div class="panel">{html_rows}</div>', unsafe_allow_html=True)

# ---------- Recent readings ----------
st.markdown('<div class="section-label">Recent sensor readings</div>', unsafe_allow_html=True)
recent = df.tail(show_rows).copy()
recent = recent.sort_values("timestamp", ascending=False)
recent["timestamp"] = recent["timestamp"].dt.strftime("%Y-%m-%d %H:%M:%S")
preferred = [c for c in ["timestamp", "source", "motion_detected", "occupied", "voltage_v", "current_ma", "power_w", "total_energy_kwh", "estimated_cost", "status"] if c in recent.columns]
st.dataframe(recent[preferred], hide_index=True, **stretch())

# Download all readings from the dashboard.
csv_bytes = df.to_csv(index=False).encode("utf-8")
st.download_button(
    "↓ Download readings as CSV",
    data=csv_bytes,
    file_name="smart_campus_energy_readings.csv",
    mime="text/csv",
)

st.markdown(
    '<div class="small-note">Prototype note: simulated readings are not real campus measurements. Occupancy is inferred from recent motion, so a motion sensor may miss someone sitting still. An alert means potential waste, not confirmed waste. The displayed cost is an estimate based on the electricity rate configured in the project.</div>',
    unsafe_allow_html=True,
)
