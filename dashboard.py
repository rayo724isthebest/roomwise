from pathlib import Path

import pandas as pd
import streamlit as st

DATA_FILE = Path("data/energy_readings.csv")

st.set_page_config(page_title="Smart Campus Energy Saver", layout="wide")
st.title("Smart Campus Energy Saver")
st.caption(
    "Prototype dashboard. The included starter program uses simulated readings, "
    "not measurements from an actual classroom."
)

if st.button("Refresh dashboard"):
    st.rerun()

if not DATA_FILE.exists():
    st.info("No readings yet. Run `python3 main.py` first, then refresh this page.")
    st.stop()

df = pd.read_csv(DATA_FILE)
if df.empty:
    st.info("The readings file is empty. Run the simulator to generate data.")
    st.stop()

df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
latest = df.iloc[-1]

c1, c2, c3, c4 = st.columns(4)
c1.metric("Latest power", f"{latest['power_w']:.2f} W")
c2.metric("Accumulated energy", f"{df['total_energy_kwh'].iloc[-1]:.8f} kWh")
c3.metric("Estimated cost", f"${df['estimated_cost'].iloc[-1]:.6f}")
c4.metric("Latest room estimate", str(latest["occupied"]))

status = str(latest["status"])
if status == "POTENTIAL ENERGY WASTE":
    st.warning("Potential energy waste detected. Review whether the device should remain on.")
else:
    st.info(f"Current system status: {status}")

st.subheader("Power over time")
chart_df = df.dropna(subset=["timestamp"]).set_index("timestamp")
st.line_chart(chart_df[["power_w"]])

st.subheader("Recent sensor readings")
st.dataframe(df.tail(20), use_container_width=True)

st.caption(
    "Occupancy is inferred from recent motion. A motion sensor can miss a person "
    "who is sitting still. An alert indicates possible waste, not confirmed waste."
)
