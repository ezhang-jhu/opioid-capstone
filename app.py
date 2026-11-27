#Emily Zhang

import json
import urllib.request

import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="US Opioid Shipments", layout="wide")


@st.cache_data
def load_data():
    df = pd.read_csv("opioid_clean.csv")
    df["fips_str"] = df["countyfips"].astype(str).str.zfill(5)
    return df


@st.cache_data
def load_counties():
    url = "https://raw.githubusercontent.com/plotly/datasets/master/geojson-counties-fips.json"
    with urllib.request.urlopen(url) as f:
        return json.load(f)


df = load_data()
counties = load_counties()

st.title("Opioid Pills Shipped per Person, US Counties 2006–2014")
st.caption("By Emily Zhang · Data: DEA ARCOS (Washington Post release) + US Census population")

with st.sidebar:
    st.header("How to use this app")
    st.markdown("""
**1. Map** – Drag the year slider. Hover over a county to see its name, population and pills per person.

**2. State trends** – Pick a state to compare it with the whole US. The table shows its top 10 counties for the year on the slider.

**3. Model** – Compare the two regression models, then pick a state, density and year to get a predicted value.

**Notes**
- Colors are capped at 100 pills/person so typical counties are visible.
- White counties = no data.
- Data shows where pills were *shipped* (pharmacy location), not where patients live.
""")

st.header("1. Where were the most pills shipped?")
st.caption("Drag the slider to change the year. Darker = more pills per person.")

year = st.slider("Year", min_value=2006, max_value=2014, value=2011)
year_data = df[df["year"] == year]

fig_map = px.choropleth(
    year_data, geojson=counties, locations="fips_str",
    color="pills_per_person", range_color=(0, 100),
    color_continuous_scale="Purples", scope="usa",
    hover_name="BUYER_COUNTY",
    hover_data={"BUYER_STATE": True, "population": ":,", "pills_per_person": ":.1f", "fips_str": False},
    labels={"pills_per_person": "Pills per person", "BUYER_STATE": "State", "population": "Population"},
)
fig_map.update_layout(margin=dict(l=0, r=0, t=0, b=0), height=550)
st.plotly_chart(fig_map, use_container_width=True)

st.header("2. How did each state change over time?")
st.caption("Choose a state to compare it with the US average.")

states = sorted(df["BUYER_STATE"].unique())
state = st.selectbox("Choose a state", states, index=states.index("WV"))


def per_person(data):
    """Total pills / total people for each year (not an average of counties)."""
    t = data.groupby("year")[["DOSAGE_UNIT", "population"]].sum().reset_index()
    t["pills_per_person"] = t["DOSAGE_UNIT"] / t["population"]
    return t[["year", "pills_per_person"]]


state_trend = per_person(df[df["BUYER_STATE"] == state])
state_trend["area"] = state
us_trend = per_person(df)
us_trend["area"] = "Whole US"
trend = pd.concat([state_trend, us_trend])

fig_trend = px.line(trend, x="year", y="pills_per_person", color="area", markers=True,
                    color_discrete_sequence=["#6a3d9a", "#aaaaaa"],
                    labels={"pills_per_person": "Pills per person", "year": "Year", "area": ""})
st.plotly_chart(fig_trend, use_container_width=True)

st.subheader(f"Top 10 counties in {state}, {year}")
top = (df[(df["BUYER_STATE"] == state) & (df["year"] == year)]
       .nlargest(10, "pills_per_person")
       [["BUYER_COUNTY", "population", "DOSAGE_UNIT", "pills_per_person"]]
       .rename(columns={"BUYER_COUNTY": "County", "population": "Population",
                        "DOSAGE_UNIT": "Pills shipped", "pills_per_person": "Pills per person"}))
st.dataframe(
    top.style.format({"Population": "{:,.0f}",
                      "Pills shipped": "{:,.0f}",
                      "Pills per person": "{:.1f}"}),
    hide_index=True, use_container_width=True)

import numpy as np
import statsmodels.formula.api as smf

st.header("3. Does population density explain it?")
st.caption("Linear regression of pills per person on population density and year, with and without state.")


@st.cache_resource
def fit_models():
    f1 = "pills_per_person ~ log_density + years_since_2006 + I(years_since_2006**2)"
    f2 = f1 + " + C(BUYER_STATE)"
    cl = {"groups": df["countyfips"]}
    m1 = smf.ols(f1, data=df).fit(cov_type="cluster", cov_kwds=cl)
    m2 = smf.ols(f2, data=df).fit(cov_type="cluster", cov_kwds=cl)
    return m1, m2


m1, m2 = fit_models()

c1, c2 = st.columns(2)
c1.metric("Model 1: density + year", f"R² = {m1.rsquared:.2f}")
c2.metric("Model 2: density + year + state", f"R² = {m2.rsquared:.2f}")

st.markdown(f"""
- Density and year alone explain only **{m1.rsquared:.0%}** of the variation between counties.
- Adding **state** raises that to **{m2.rsquared:.0%}**: *where* a county is matters more than how rural it is.
- Each ~2.7× increase in density predicts **{m1.params['log_density']:.1f} more pills per person** (Model 1).
""")

st.subheader("Try it: predict pills per person")
p1, p2, p3 = st.columns(3)
p_state = p1.selectbox("State", states, index=states.index("WV"))
p_density = p2.number_input("People per square mile", min_value=1.0, max_value=70000.0, value=100.0)
p_year = p3.slider("Prediction year", 2006, 2014, 2011)

new = pd.DataFrame({"log_density": [np.log(p_density)],
                    "years_since_2006": [p_year - 2006],
                    "BUYER_STATE": [p_state]})
pred = m2.predict(new).iloc[0]
us_val = us_trend.loc[us_trend["year"] == p_year, "pills_per_person"].iloc[0]

st.metric("Predicted pills per person (Model 2)", f"{pred:.1f}",
          delta=f"{pred - us_val:+.1f} vs. US average", delta_color="inverse")
st.caption("Limitations: shipments are recorded at the pharmacy's county, not where patients live; "
           "R² of 0.29 means most variation is still unexplained.")