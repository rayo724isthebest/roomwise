from pathlib import Path

import pandas as pd
import streamlit as st

# Keep this path aligned with DATA_FILE in config.py.
DATA_FILE = Path("data/energy_readings.csv")

st.set_page_config(
    page_title="Smart Campus | Energy Monitor",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------- Styling ----------
st.markdown(
    """
    <style>
      @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap');
      html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
      .stApp { background: #0b1220; color: #e8eef8; }
      [data-testid="stSidebar"] { background: #101a2b; border-right: 1px solid #233149; }
      [data-testid="stHeader"] { background: rgba(11,18,32,0.92); }
      h1, h2, h3 { font-family: 'Space Grotesk', sans-serif !important; color: #f4f7fb; }
      .hero { padding: 1.35rem 1.5rem; border: 1px solid #263650; border-radius: 18px;
              background: linear-gradient(120deg,#14243a 0%,#101a2b 60%,#172b35 100%); margin-bottom: 1.2rem; }
      .eyebrow { color: #75d7c2; font-size: .72rem; font-weight: 700; letter-spacing: .16em; }
      .hero-title { font-family: 'Space Grotesk',sans-serif; font-size: 2rem; font-weight: 700; margin: .25rem 0; color: #f5f8fc; }
      .hero-sub { color: #a9b8cc; font-size: .92rem; }
      .metric-card { background: #121f32; border: 1px solid #263650; border-radius: 15px; padding: 1rem 1.05rem; min-height: 112px; }
      .metric-label { color: #9fb0c7; font-size: .78rem; font-weight: 600; }
      .metric-value { color: #f4f7fb; font-family: 'Space Grotesk',sans-serif; font-size: 1.7rem; font-weight: 700; margin-top: .35rem; }
      .metric-help { color: #8093ad; font-size: .72rem; margin-top: .15rem; }
      .section-label { color: #9fb0c7; text-transform: uppercase; letter-spacing: .12em; font-size: .72rem; font-weight: 700; margin: .4rem 0 .6rem; }
      .status-box { padding: .9rem 1rem; border-radius: 13px; border: 1px solid #34445d; background: #142238; }
      .status-good { border-color: #1e705d; background: #102a2a; }
      .status-warn { border-color: #8a672c; background: #302719; }
      .status-title { font-weight: 700; color: #f5f8fc; }
      .status-copy { color: #a9b8cc; font-size: .83rem; margin-top: .2rem; }
      div[data-testid="stDataFrame"] { border: 1px solid #263650; border-radius: 12px; overflow: hidden; }
      .small-note { color: #8395ad; font-size: .76rem; }
      div.stButton > button { border-radius: 10px; border: 1px solid #36506f; background: #1b3550; color: #eaf2fc; font-weight: 600; }
      div.stButton > button:hover { border-color: #75d7c2; color: white; }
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
    if st.button("↻ Refresh readings", use_container_width=True):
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
            return "Vacant (estimate)"
        return value.title()
    return "Occupied" if bool(value) else "Vacant (estimate)"

power = float(latest["power_w"]) if pd.notna(latest["power_w"]) else 0.0
energy = float(latest["total_energy_kwh"]) if pd.notna(latest["total_energy_kwh"]) else 0.0
cost = float(latest["estimated_cost"]) if pd.notna(latest["estimated_cost"]) else 0.0
occupancy = occupancy_text(occupied)

m1, m2, m3, m4 = st.columns(4)
metrics = [
    (m1, "CURRENT POWER", f"{power:.2f} W", "Latest sensor reading"),
    (m2, "TOTAL ENERGY", f"{energy:.6f} kWh", "Accumulated since collector started"),
    (m3, "ESTIMATED COST", f"${cost:.4f}", "Based on configured electricity rate"),
    (m4, "ROOM ACTIVITY", occupancy, "Motion-based occupancy estimate"),
]
for col, label, value, help_text in metrics:
    with col:
        st.markdown(
            f'<div class="metric-card"><div class="metric-label">{label}</div><div class="metric-value">{value}</div><div class="metric-help">{help_text}</div></div>',
            unsafe_allow_html=True,
        )

st.write("")

# ---------- Charts ----------
left, right = st.columns([1.65, 1])
with left:
    st.markdown('<div class="section-label">Power consumption over time</div>', unsafe_allow_html=True)
    chart_data = df.set_index("timestamp")[["power_w"]].rename(columns={"power_w": "Power (W)"})
    st.line_chart(chart_data, height=300, use_container_width=True)
with right:
    st.markdown('<div class="section-label">Room and sensor details</div>', unsafe_allow_html=True)
    st.markdown(f"**Latest update**  \n{latest['timestamp'].strftime('%b %d, %Y · %I:%M:%S %p')}")
    st.markdown(f"**Data source**  \n{source.title()}")
    if "motion_detected" in df.columns:
        motion = latest["motion_detected"]
        st.markdown(f"**Motion detected**  \n{str(motion).title()}")
    if "voltage_v" in df.columns and pd.notna(latest.get("voltage_v")):
        st.markdown(f"**Voltage**  \n{float(latest['voltage_v']):.2f} V")
    if "current_ma" in df.columns and pd.notna(latest.get("current_ma")):
        st.markdown(f"**Current**  \n{float(latest['current_ma']):.1f} mA")
    st.markdown(f"**Readings collected**  \n{len(df):,}")

# ---------- Recent readings ----------
st.markdown('<div class="section-label">Recent sensor readings</div>', unsafe_allow_html=True)
recent = df.tail(show_rows).copy()
recent = recent.sort_values("timestamp", ascending=False)
recent["timestamp"] = recent["timestamp"].dt.strftime("%Y-%m-%d %H:%M:%S")
preferred = [c for c in ["timestamp", "source", "motion_detected", "occupied", "voltage_v", "current_ma", "power_w", "total_energy_kwh", "estimated_cost", "status"] if c in recent.columns]
st.dataframe(recent[preferred], use_container_width=True, hide_index=True)

# Download filtered readings from the dashboard.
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
