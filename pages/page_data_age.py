#--------------------             
# Author : Serge Zaugg
# Description : data age page page 
#--------------------

# import streamlit as st
# from streamlit import session_state as ss
# from src.utils_ui import ui_render_landing_page

# with st.sidebar:
#     st.markdown("""
#     :primary[Summary:] Data age of weekly and monthly data.  
#     """)

# ui_render_landing_page(
#     df_age = ss.df_weeks_max_date, 
#     height_fig = 100, height_cont = 170,
#     col_tit = ["Weekly Data", "Weekly diseases-radar (Latest 6 month shown)"], 
#     key = "w_", 
# )

# ui_render_landing_page(
#     df_age = ss.df_months_max_date, 
#     height_fig = 500, height_cont = 490,
#     col_tit = ["Monthly Data", "Monthly diseases-radar (Latest 2 years shown)"], 
#     key = "m_",
# )

# st.caption("Tip: (1) Scroll down to see more (2) Hover mouse over lines to see values")
