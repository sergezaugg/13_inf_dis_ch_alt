# --------------------
# Author : Serge Zaugg
# Description : landing page 
# --------------------

import streamlit as st
from streamlit import session_state as ss

from src.utils_ui import add_vert_caption, make_mini_trend_single_plot

if ss.status == "error":
    st.warning("Cannot load content", width = 300)
    st.stop()

with st.sidebar:
    with st.container(border=True):
        selected_outcome = st.radio(
            "Select outcome",
            options=["Incidence", "Count"],
            index=0,
            key="xxdvfgghjkloiww4",
            horizontal=True,
        )

if selected_outcome == "Incidence":
    yvars = ["incValue", "incValue_ma"]
if selected_outcome == "Count":
    yvars = ["value", "value_ma"]


# ----------------------------
df_plot = ss.df_weeks_recent
plots = []
for dis_name, df_disease in df_plot.groupby("disease"):
    plt = make_mini_trend_single_plot(
        df_disease,
        height=160,
        width=120,
        y_var1=yvars[0],
        y_var2=yvars[1],
        tit=dis_name,
        show_points = True,
        show_trend = False,
    )
    latest_date = df_disease["date"].max()
    plots.append([dis_name, plt, latest_date])

st.caption("Weekly diseases-radar (Latest 6 month shown)")

grid = st.grid(
    columns=2,
    gap="xsmall",
    border=True,
    row_height="content",
    width="stretch",
)

for fig in plots:
    with grid.cell():
        c1, c2 = st.columns([10, 1])
        c1.altair_chart(fig[1], theme="streamlit", width="stretch")
        with c2:
            add_vert_caption(text="Upd-" + str(fig[2].date()), height=190)


# ----------------------------
df_plot = ss.df_months_recent
plots = []
for dis_name, df_disease in df_plot.groupby("disease"):
    plt = make_mini_trend_single_plot(
        df_disease,
        height=90,
        width=40,
        y_var1=yvars[0],
        y_var2=yvars[1],
        tit=dis_name,
        show_points = False,
        show_trend = False,
    )
    latest_date = df_disease["date"].max()
    plots.append([dis_name, plt, latest_date])

st.caption("Monthly diseases-radar (Latest 2 years shown)")

with st.container(height=500, border=False):
    grid = st.grid(
        columns=7,
        min_column_width=10,
        gap="xxsmall",
        vertical_alignment="top",
        border=True,
        row_height="content",
        width="stretch",
        height="content"
    )

for fig in plots:
    with grid.cell():
        # c1, c2 = st.columns([10, 1])
        st.altair_chart(fig[1], theme="streamlit", width="stretch")
        # with c2:
        #     add_vert_caption(text="Upd-" + str(fig[2].date()), height=110)

