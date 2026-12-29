# --------------------
# Author : Serge Zaugg
# Description : Visualize weekly data with trend
# --------------------

import streamlit as st
from streamlit import session_state as ss

from src.utils_ui import ui_render_ma_resid_page

if ss.status == "error":
    st.warning("Cannot load content, Something went wrong with data download")
    st.stop()
    
with st.sidebar:
    st.markdown("""
    :primary[Summary:] Explore short-term trend from weekly incidence.
    """)

# title at top
titl = """
    <span>Short-term trend (orange)</span>
    <span>and weekly values (yellow)</span>
    """

with st.spinner("Rendering plots"):
    ui_render_ma_resid_page(
        dat_wide=ss.df_weeks_all_concat,
        key="ui_trend_w_",
        left_title=titl,
        seasonality="week",
    )
