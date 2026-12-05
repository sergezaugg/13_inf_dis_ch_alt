
import streamlit as st
import numpy as np
import pandas as pd
import altair as alt
from streamlit import session_state as ss

from src.utils_ui import make_mini_trend_single_plot

# helper function 
def add_vert_caption(text, height):
    st.markdown(
    f"""
        <div style="
            writing-mode: vertical-rl;
            transform: rotate(180deg);
            display: flex;
            align-items: center;
            justify-content: center;
            text-align: center;
            color: #888888;
            font-size: 11px;
            height: {height}px;
            width: 15px;
            margin: auto;
            font-size: 15px;
        ">
            {text}    
        </div>
    """,
    unsafe_allow_html=True
    )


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
    latest_date = df_disease["date"].max()
    plots.append([dis_name, plt, latest_date])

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
        c1,c2 = st.columns([10,1]) 
        c1.altair_chart(fig[1], theme="streamlit", width="stretch")
        with c2:
            add_vert_caption(text = "Upd-"+str(fig[2].date()), height = 190)
     


# ----------------------------
df_plot = ss.df_months_recent
plots = []
for dis_name, df_disease in df_plot.groupby("disease"):
    plt = make_mini_trend_single_plot(
        df_disease, height = 120, width = 50, y_var1 = yvars[0], y_var2 = yvars[1], tit = dis_name,
    )
    latest_date = df_disease["date"].max()
    plots.append([dis_name, plt, latest_date])

st.text("Monthly diseases-radar (Latest 2 years shown)")

with st.container(height=459, border=True):
    grid = st.grid(
        columns=5,
        gap="xsmall",
        border=True,
        row_height=140,
        width="stretch", 
    )

for fig in plots:    
    with grid.cell():
        c1,c2 = st.columns([10,1]) 
        c1.altair_chart(fig[1], theme="streamlit", width="stretch")
        with c2:
            add_vert_caption(text = "Upd-"+str(fig[2].date()), height = 110)

st.caption("Tip: (1) Scroll down to see more (2) Hover mouse over lines to see date and value")
