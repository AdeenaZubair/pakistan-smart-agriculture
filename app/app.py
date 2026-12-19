"""Pakistan Smart Agriculture System. Run with: streamlit run app.py"""
from io import BytesIO
from pathlib import Path
import joblib
import altair as alt
import numpy as np
import pandas as pd
import streamlit as st
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table

HERE = Path(__file__).parent
SEASON = {"Wheat": "Rabi (winter)", "Rice": "Kharif (summer)", "Maize": "Kharif (summer)",
          "Cotton": "Kharif (summer)", "Sugarcane": "Annual"}
st.set_page_config(page_title="Pakistan Smart Agriculture", page_icon="🌾", layout="wide")

@st.cache_data
def load_data():
    return pd.read_csv(HERE / "clean_crop_rainfall.csv")

@st.cache_resource
def load_models():
    return joblib.load(HERE / "crop_models.joblib")

@st.cache_data
def scores(df):
    """Score each district against other districts growing the SAME crop (0 to 100)."""
    rows = []
    for (crop, district), g in df.groupby(["crop", "district"]):
        g = g.sort_values("year")
        last = g.tail(5)
        # skip old, very short or very small-area records
        if len(g) < 10 or g.year.max() < 2022 or last.area_000ha.mean() < 1:
            continue
        y = last.yield_t_per_ha
        rows.append([crop, district, y.mean(), y.std() / y.mean(),
                     y.mean() / g.iloc[-10:-5].yield_t_per_ha.mean()])
    s = pd.DataFrame(rows, columns=["crop", "district", "avg", "variation", "trend"])
    rank = lambda col: s.groupby("crop")[col].rank(pct=True)
    s["score"] = 100 * (0.6 * rank("avg") + 0.2 * (1 - rank("variation")) + 0.2 * rank("trend"))
    s["category"] = pd.cut(s.score, [-1, 40, 66, 101], labels=["Low", "Moderate", "Good"]).astype(str)
    return s

def estimate(history, model, rain_pre):
    """Estimate the season after the latest record."""
    latest = history.iloc[-1]
    row = pd.DataFrame([{
        "district": latest.district, "year": latest.year + 1,
        "prev_yield": latest.yield_t_per_ha, "prev_area": latest.area_000ha,
        "avg_yield_5": history.tail(5).yield_t_per_ha.mean(),
        "rain_pre_mm": rain_pre, "rain_normal_mm": latest.rain_normal_mm}])
    pred = model["pipeline"].predict(row[model["features"] + ["district"]])[0]
    if model["target"] == "change":
        pred += latest.yield_t_per_ha
    return max(float(pred), 0.0)

def pdf_report(title, facts, alternatives):
    buffer, style = BytesIO(), getSampleStyleSheet()
    parts = [Paragraph(title, style["Title"]), Table(facts, hAlign="LEFT"), Spacer(1, 14),
             Paragraph("Other crops in this district", style["Heading2"]),
             Table(alternatives, hAlign="LEFT") if len(alternatives) > 1
             else Paragraph("Not enough recent data to compare.", style["Normal"]),
             Spacer(1, 14), Paragraph("Decision support only, not certified agricultural advice. "
             "Profit, soil, irrigation and pests are not considered.", style["Italic"])]
    SimpleDocTemplate(buffer).build(parts)
    return buffer.getvalue()

def draw(data, column, label, kind):
    """Line or bar chart that always starts at zero (no negative axis)."""
    top = float(data[column].max()) * 1.1 or 1.0
    mark = alt.Chart(data).mark_line(color="#2E7D32") if kind == "line" else alt.Chart(data).mark_bar(color="#2E7D32")
    chart = mark.encode(
        x=alt.X("Year:O", title="Year", axis=alt.Axis(labelAngle=-90)),
        y=alt.Y(f"{column}:Q", title=label, scale=alt.Scale(domain=[0, top])),
        tooltip=["Year", alt.Tooltip(f"{column}:Q", title=label, format=".2f")]).properties(height=300)
    try:
        st.altair_chart(chart, width="stretch")          # newer Streamlit
    except TypeError:
        st.altair_chart(chart, use_container_width=True)  # older Streamlit

try:
    df, models = load_data(), load_models()
except Exception as error:
    st.error(f"Could not load the data or models. Keep both files beside app.py. Details: {error}")
    st.stop()

st.title("🌾 Pakistan Smart Agriculture System")
st.write("Check how a crop has performed in your district and what else grows well there.")

st.sidebar.header("Your farm")
province = st.sidebar.selectbox("Province", sorted(df.province.unique()))
district = st.sidebar.selectbox("District", sorted(df[df.province == province].district.unique()))
local = df[df.district == district]
crop = st.sidebar.selectbox("Crop", sorted(local.crop.unique()))
history = local[local.crop == crop].sort_values("year")
latest = history.iloc[-1]
st.sidebar.write(f"Season: {SEASON[crop]}")

usual = history.rain_pre_mm.mean()
rain_pre = st.sidebar.number_input("Rain before sowing (mm)", 0.0, 2000.0,
                                   float(round(usual)), help="Starts at this area's usual value.",
                                   key=f"rain-{district}-{crop}")

unit = "source units/ha" if crop == "Cotton" else "t/ha"
can_estimate = latest.year >= 2022 and len(history) >= 10 and crop in models
prediction = estimate(history, models[crop], rain_pre) if can_estimate else None
all_scores = scores(df)
mine = all_scores[(all_scores.district == district)].sort_values("score", ascending=False)
current = mine[mine.crop == crop]
category = current.category.iloc[0] if len(current) else "Not enough data"

a, b, c = st.columns(3)
a.metric(f"Last yield, {latest.fy} ({unit})", f"{latest.yield_t_per_ha:.2f}")
b.metric(f"Model estimate, next season ({unit})", f"{prediction:.2f}" if can_estimate else "Not available")
c.metric("Suitability", category)
if not can_estimate:
    st.warning("No estimate: this district and crop need at least 10 records, including recent ones.")
elif crop in ("Wheat", "Maize", "Sugarcane"):
    st.info("In testing, last year's yield was more accurate than the model for this crop.")
else:
    st.info("In testing, the model was more accurate than using last year's yield for this crop.")

left, right = st.columns(2)
chart = history.assign(Year=history.year.astype(str))
left.subheader(f"Yield history ({unit})")
with left:
    draw(chart, "yield_t_per_ha", "Yield", "line")
right.subheader("Season rainfall in this division (mm)")
with right:
    draw(chart, "rain_season_mm", "Rainfall (mm)", "line")
st.subheader("Production history (thousand units)")
draw(chart, "production_000t", "Production", "bar")

st.subheader("Other crops in this district")
others = mine[mine.crop != crop]
table = pd.DataFrame({"Crop": others.crop, "Season": others.crop.map(SEASON),
                      "Score": others.score.round().astype(int), "Category": others.category})
if table.empty:
    st.write("Not enough recent data to compare other crops.")
else:
    st.dataframe(table, hide_index=True)
st.caption("Score compares this district with other districts growing the same crop: recent yield 60%, "
           "stability 20%, trend 20%. Compare crops within the same season. It does not measure profit. "
           "Models were trained on records up to 2020-21.")

facts = [["Province", province], ["District", district], ["Crop", crop],
         ["Last yield", f"{latest.yield_t_per_ha:.2f} {unit} ({latest.fy})"],
         ["Model estimate", f"{prediction:.2f} {unit}" if can_estimate else "Not available"],
         ["Average season rain", f"{history.rain_season_mm.mean():.0f} mm"],
         ["Suitability", category]]
st.download_button("Download PDF report",
                   pdf_report("Crop analysis report", facts, [list(table.columns)] + table.values.tolist()),
                   file_name=f"{crop}_{district}.pdf".replace(" ", "_"), mime="application/pdf")
