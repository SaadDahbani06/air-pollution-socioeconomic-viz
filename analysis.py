# %%
# =============================================================================
# Data Visualization Final Project
# =============================================================================
# Project Title: Visualizing Global Air Pollution and Its Socioeconomic Impact
# Team Members: Saad Dahbani & Jason Vaidman
# =============================================================================
# Goal:
# Use the Our World in Data (OWID) CO₂ dataset as a proxy for global
# air-pollution-related emissions and explore how emissions relate to
# population size and economic indicators (GDP, GDP per capita) over time.
# =============================================================================

# %%
# STEP 1: Imports
# =============================================================================
import pandas as pd
import numpy as np

import plotly.express as px
import plotly.graph_objects as go

from plotly.subplots import make_subplots
from ipywidgets import interact, Dropdown, IntSlider, VBox, HBox, Checkbox

# For nicer display in Jupyter
pd.set_option("display.max_columns", 50)

# %%
# STEP 2: Load & Inspect Data
# =============================================================================
# Dataset Source: OWID CO₂ Data (https://github.com/owid/co2-data)
# Download the CSV and set the path below.
# =============================================================================

DATA_PATH = "/Users/saaddahbani/Downloads/owid-co2-data.csv"  

df_raw = pd.read_csv(DATA_PATH)
print("Dataset loaded successfully.")
print("Number of rows:", len(df_raw))
print("Example columns:", list(df_raw.columns)[:15])

# %%
# STEP 3: Data Cleaning & Feature Engineering
# =============================================================================
# - Keep only country-level rows (exclude aggregates like 'World', 'Africa', etc.)
#   OWID uses iso_code with 3 letters for countries and other codes for regions.
# - Keep relevant variables.
# - Create GDP per capita.
# =============================================================================

# Keep only rows with a 3-letter ISO code (country level)
df = df_raw.copy()
df = df[df["iso_code"].astype(str).str.len() == 3]

# Core columns we want (some may be missing in older versions, so we check)
base_cols = ["country", "iso_code", "year", "population", "gdp",
             "co2", "co2_per_capita", "co2_per_gdp"]

available_cols = [c for c in base_cols if c in df.columns]
df = df[available_cols].copy()

# Drop rows without country, year, or total CO2 (basic requirement)
df = df.dropna(subset=["country", "year", "co2"])

# Ensure year is int
df["year"] = df["year"].astype(int)

# Create GDP per capita if possible
if {"gdp", "population"}.issubset(df.columns):
    df["gdp_per_capita"] = df["gdp"] / df["population"]
else:
    df["gdp_per_capita"] = np.nan

print("Cleaned dataset shape:", df.shape)
print("Years range:", df["year"].min(), "to", df["year"].max())

# %%
# OPTIONAL: Add continent if available in original data
# =============================================================================
if "continent" in df_raw.columns:
    df = df.merge(
        df_raw[["country", "year", "continent"]],
        on=["country", "year"],
        how="left",
        suffixes=("", "_y")
    )
    if "continent_y" in df.columns:
        df["continent"] = df["continent"].fillna(df["continent_y"])
        df = df.drop(columns=["continent_y"])
else:
    df["continent"] = np.nan

# %%
# Preview
df.tail()

# %%
# STEP 4: Helper Functions for Filtering
# =============================================================================

def get_year_range():
    """Return the min and max year in the cleaned dataset."""
    return int(df["year"].min()), int(df["year"].max())


def get_df_for_year(year):
    """Return data for a specific year, dropping rows with missing required values."""
    return df[df["year"] == year].copy()


# %%
# STEP 5: Global Choropleth Map (Interactive)
# =============================================================================
# We build an interactive function:
# - Year slider
# - Metric dropdown (co2_per_capita, co2, co2_per_gdp)
# =============================================================================

def plot_global_map(year=2015, metric="co2_per_capita"):
    year = int(year)
    d = get_df_for_year(year)

    # Make sure the metric exists
    if metric not in d.columns:
        raise ValueError(f"Metric '{metric}' not found in dataframe columns.")

    d = d.dropna(subset=[metric, "iso_code"])

    metric_labels = {
        "co2_per_capita": "CO₂ per capita (tons/person)",
        "co2": "Total CO₂ emissions (million tons)",
        "co2_per_gdp": "CO₂ per unit of GDP (kg per dollar)"
    }

    title_labels = {
        "co2_per_capita": "CO₂ Emissions per Capita",
        "co2": "Total CO₂ Emissions",
        "co2_per_gdp": "CO₂ Intensity of GDP"
    }

    fig = px.choropleth(
        d,
        locations="iso_code",
        color=metric,
        hover_name="country",
        color_continuous_scale="Reds",
        title=f"Global {title_labels.get(metric, metric)} — {year}",
        labels={metric: metric_labels.get(metric, metric)}
    )

    fig.update_layout(
        margin=dict(l=0, r=0, t=50, b=0),
        coloraxis_colorbar=dict(title=metric_labels.get(metric, metric))
    )
    fig.show()


min_year, max_year = get_year_range()

metric_dropdown = Dropdown(
    options=[
        ("CO₂ per capita", "co2_per_capita"),
        ("Total CO₂", "co2"),
        ("CO₂ per GDP", "co2_per_gdp")
    ],
    value="co2_per_capita",
    description="Metric:"
)

year_slider_map = IntSlider(
    value=2015 if 2015 >= min_year and 2015 <= max_year else min_year,
    min=min_year,
    max=max_year,
    step=1,
    description="Year:"
)

@interact(year=year_slider_map, metric=metric_dropdown)
def interactive_global_map(year, metric):
    plot_global_map(year, metric)

# %%
# STEP 6: Scatter Plot – GDP per Capita vs CO₂ per Capita
# =============================================================================
# - Year slider
# - Optional log scale for GDP per capita
# =============================================================================

def plot_gdp_vs_co2(year=2015, log_x=False):
    year = int(year)
    d = get_df_for_year(year)

    # Need gdp_per_capita and co2_per_capita
    needed_cols = ["gdp_per_capita", "co2_per_capita", "population"]
    available_needed = [c for c in needed_cols if c in d.columns]
    d = d.dropna(subset=available_needed)

    if d.empty:
        print(f"No data available for year {year} with required columns.")
        return

    fig = px.scatter(
        d,
        x="gdp_per_capita",
        y="co2_per_capita",
        size="population",
        hover_name="country",
        title=f"CO₂ Emissions vs GDP per Capita — {year}",
        labels={
            "gdp_per_capita": "GDP per Capita (USD)",
            "co2_per_capita": "CO₂ per Capita (tons)",
            "population": "Population"
        },
        size_max=80
    )

    if log_x:
        fig.update_xaxes(type="log", title="GDP per Capita (log scale, USD)")

    fig.update_layout(
        margin=dict(l=0, r=0, t=50, b=0)
    )
    fig.show()


year_slider_scatter = IntSlider(
    value=2015 if 2015 >= min_year and 2015 <= max_year else min_year,
    min=min_year,
    max=max_year,
    step=1,
    description="Year:"
)

log_checkbox = Checkbox(
    value=False,
    description="Log scale GDP"
)

@interact(year=year_slider_scatter, log_x=log_checkbox)
def interactive_scatter(year, log_x):
    plot_gdp_vs_co2(year, log_x)

# %%
# STEP 7: Country-Level Time Series – CO₂ Over Time
# =============================================================================
# - Country dropdown
# - Metric dropdown (co2_per_capita vs total co2)
# =============================================================================

country_dropdown = Dropdown(
    options=sorted(df["country"].dropna().unique()),
    value="United States" if "United States" in df["country"].values else sorted(df["country"].dropna().unique())[0],
    description="Country:"
)

metric_dropdown_ts = Dropdown(
    options=[
        ("CO₂ per capita", "co2_per_capita"),
        ("Total CO₂", "co2"),
    ],
    value="co2_per_capita",
    description="Metric:"
)

def plot_country_time_series(country="United States", metric="co2_per_capita"):
    d = df[df["country"] == country].copy()
    d = d.dropna(subset=[metric])

    if d.empty:
        print(f"No data available for {country} and metric {metric}.")
        return

    metric_labels = {
        "co2_per_capita": "CO₂ per Capita (tons/person)",
        "co2": "Total CO₂ Emissions"
    }

    fig = px.line(
        d,
        x="year",
        y=metric,
        markers=True,
        title=f"{metric_labels.get(metric, metric)} Over Time — {country}",
        labels={
            "year": "Year",
            metric: metric_labels.get(metric, metric)
        }
    )

    fig.update_layout(
        xaxis=dict(dtick=5),
        margin=dict(l=0, r=0, t=50, b=0)
    )
    fig.show()


@interact(country=country_dropdown, metric=metric_dropdown_ts)
def interactive_country_ts(country, metric):
    plot_country_time_series(country, metric)

# %%
# END OF FILE
# =============================================================================
# This code provides an interactive data visualization project
# exploring global air pollution (CO₂ emissions) and its socioeconomic
# impact using the OWID CO₂ dataset.
# Users can explore global maps, scatter plots, and country-level
# time series through interactive widgets.
# =============================================================================

# %%

# %%
# STEP 8: Global Trends – Economic Growth vs CO₂ Intensity
# =============================================================================
# Goal for slide:
# Show that:
#   - Global GDP has increased dramatically over time
#   - CO₂ per unit of GDP ("CO₂ intensity") has gone down
# → This supports a key insight: partial decoupling between economic growth
#   and emission BUT total emissions are still very very high.
# =============================================================================

def plot_global_growth_vs_co2_intensity(start_year=1960):
    # We need total global CO2 and GDP by year
    needed_cols = ["year", "co2", "gdp"]
    for col in needed_cols:
        if col not in df.columns:
            raise ValueError(f"Column '{col}' is missing from df.")
    
    d = df.dropna(subset=["co2", "gdp"]).copy()
    
    # Aggregate to global level per year
    global_yearly = (
        d.groupby("year")
         .agg(
             total_co2=("co2", "sum"),  # in tons
             total_gdp=("gdp", "sum")   # in USD
         )
         .reset_index()
    )
    
    # Filter to modern period for clearer story
    global_yearly = global_yearly[global_yearly["year"] >= start_year]

    # Compute CO2 intensity: tons of CO2 per unit of GDP (e.g., per $1,000)
    # You can adjust the scaling factor for nicer numbers on the plot.
    scale_gdp = 1e12      # for trillions of USD
    scale_intensity = 1e3 # CO2 per $1,000 of GDP

    global_yearly["gdp_trillions"] = global_yearly["total_gdp"] / scale_gdp
    global_yearly["co2_intensity"] = (
        global_yearly["total_co2"] / (global_yearly["total_gdp"] / scale_intensity)
    )

    # Build a dual-axis line chart
    fig = make_subplots(
        specs=[[{"secondary_y": True}]],
        subplot_titles=[f"Global Economic Growth vs CO₂ Intensity (since {start_year})"]
    )

    # Left axis: GDP
    fig.add_trace(
        go.Scatter(
            x=global_yearly["year"],
            y=global_yearly["gdp_trillions"],
            mode="lines+markers",
            name="Global GDP (trillions USD)"
        ),
        secondary_y=False
    )

    # Right axis: CO2 intensity
    fig.add_trace(
        go.Scatter(
            x=global_yearly["year"],
            y=global_yearly["co2_intensity"],
            mode="lines+markers",
            name="CO₂ intensity (tons per $1,000 GDP)"
        ),
        secondary_y=True
    )

    fig.update_layout(
        title_text="Global GDP vs CO₂ Intensity Over Time",
        margin=dict(l=40, r=40, t=60, b=40),
        legend=dict(x=0.02, y=0.98)
    )

    fig.update_xaxes(title_text="Year")

    fig.update_yaxes(
        title_text="Global GDP (trillions USD)",
        secondary_y=False
    )
    fig.update_yaxes(
        title_text="CO₂ intensity (tons per $1,000 GDP)",
        secondary_y=True
    )

    fig.show()


# Call the function once to generate the figure
plot_global_growth_vs_co2_intensity(start_year=1960)

# %%
