# Global Air Pollution & Socioeconomic Impact

Interactive data visualization project exploring how CO₂ emissions relate to population size and economic indicators (GDP, GDP per capita) across countries over time.

**Built with:** Python, Plotly, ipywidgets, pandas

## Visualizations

- **Global Choropleth Map** — Interactive world map of CO₂ per capita, total CO₂, or CO₂ intensity by year
- **Scatter Plot** — GDP per capita vs CO₂ per capita (bubble size = population), with optional log scale
- **Country Time Series** — CO₂ trends over time for any country
- **Dual-Axis Chart** — Global GDP growth vs declining CO₂ intensity since 1960

## Key Insight

Global GDP has grown dramatically while CO₂ per unit of GDP has declined — evidence of partial decoupling between economic growth and emissions. However, total emissions remain very high.

## Setup

```bash
pip install pandas numpy plotly ipywidgets
jupyter nbextension enable --py widgetsnbextension
```

**Data:** Download `owid-co2-data.csv` from [Our World in Data](https://github.com/owid/co2-data) and update `DATA_PATH` in the notebook.

## Authors

Saad Dahbani & Jason Vaidman
