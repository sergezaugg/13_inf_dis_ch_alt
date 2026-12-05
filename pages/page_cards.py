
import streamlit as st
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import altair as alt
from streamlit import session_state as ss

from src.utils_ui import make_mini_trend_single_plot

st.set_page_config(layout="wide")

# yvars = ["value", "value_ma"]


with st.sidebar:
    st.markdown("""
    :primary[Summary:] Past 6 months of diseases with weekly data (Upper panel)
    and past 2 years of diseases with monthly data (Lower panel).  
    """)

with st.sidebar:
    with st.container(border=True):
        selected_outcome = st.radio("Select outcome", options = ["Incidence", "Count"], index=0, key = "xxdvfgghjkloiww4", horizontal=True)

if selected_outcome == "Incidence": 
    yvars = ["incValue", "incValue_ma"]     
if selected_outcome == "Count":
    yvars = ["value", "value_ma"]



# ----------------------------

df_plot = ss.df_weeks_recent

plots = []

for dis_name, df_disease in df_plot.groupby("disease"):
    plt = make_mini_trend_single_plot(
        df_disease, height = 180, width = 120, y_var1 = yvars[0], y_var2 = yvars[1], tit = dis_name,
    )
    plots.append([dis_name, plt])

st.text("Weekly diseases-radar (Latest 6 month shown)")


grid = st.grid(
    columns=2,
    gap="xsmall",
    border=True,
    row_height=210,
    width="stretch", 
)


for fig in plots:    
    with grid.cell():
        st.altair_chart(fig[1], theme="streamlit", width="stretch")


# ----------------------------

df_plot = ss.df_months_recent

plots = []

for dis_name, df_disease in df_plot.groupby("disease"):
    plt = make_mini_trend_single_plot(
        df_disease, height = 120, width = 50, y_var1 = yvars[0], y_var2 = yvars[1], tit = dis_name,
    )
    plots.append([dis_name, plt])

st.text("Monthly diseases-radar (Latest 2 years shown)")

with st.container(height=450, border=True):
    grid = st.grid(
        columns=7,
        gap="xsmall",
        border=True,
        row_height=140,
        width="stretch", 
    )


for fig in plots:    
    with grid.cell():
        st.altair_chart(fig[1], theme="streamlit", width="stretch")

st.caption("Tip: (1) Scroll down to see more (2) Hover mouse over lines to see date and value")
