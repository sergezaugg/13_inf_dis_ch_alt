# --------------------
# Author : Serge Zaugg
# Description : Visualize monthly data with trend
# --------------------

import streamlit as st
from streamlit import session_state as ss

from src.utils_ui import ui_render_ma_resid_page

with st.sidebar:
    st.markdown("""
    :primary[Summary:] Explore long-term trend from monthly incidence.
    """)

# title at top
titl = """
    <span>Long-term trend from 12 month moving window (orange)</span>
    <span> and monthly values (yellow)</span>
    """

with st.spinner("Rendering plots"):
    ui_render_ma_resid_page(
        dat_wide=ss.df_months_all_concat,
        key="ui_trend_m_",
        left_title=titl,
        seasonality="month",
    )
