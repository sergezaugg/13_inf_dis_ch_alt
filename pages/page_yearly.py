# --------------------
# Author : Serge Zaugg
# Description : Visualize yearly data
# --------------------

import streamlit as st
from streamlit import session_state as ss

from src.utils_ui import ui_render_basic_facet_plot_page

if ss.status == "error":
    st.warning("Cannot load content", width = 300)
    st.stop()
    
with st.spinner("Rendering plots"):
    ui_render_basic_facet_plot_page(
        data=ss.df_years_all_concat,
        key="ui_trace_y_",
        df_for_selector = ss.df_ov_yearly 
    )
