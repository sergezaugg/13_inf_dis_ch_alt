# --------------------
# Author : Serge Zaugg
# Description : Visualize monthly data with trend
# --------------------

import streamlit as st
from streamlit import session_state as ss

from src.utils_ui import ui_render_ma_resid_page

if ss.status == "error":
    st.warning("Cannot load content", width = 300)
    st.stop()

# title at top
titl = """
    <span>Long-term trend from 12 month moving window (orange)</span>
    <span> and monthly values (yellow)</span>
    """

import streamlit as st

with st.spinner("Rendering plots"):
    ui_render_ma_resid_page(
        dat_wide=ss.df_months_all_concat,
        key="ui_trend_m_",
        left_title=titl,
        seasonality="month",
        df_for_selector = ss.df_ov_monthly,
    )
