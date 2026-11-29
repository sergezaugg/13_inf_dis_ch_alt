#--------------------             
# Author : Serge Zaugg
# Description : Page with disease info 
#--------------------

import streamlit as st
from streamlit import session_state as ss

with st.sidebar:
    st.markdown("""
    :primary[Summary:] Tabular overview of mandatory reported (oblig) diseases.  
    """)

# prepare data for table display 
df_display = ss.df_overview
cols = ['disease', 'dis_abbrev', 'type', 'description', 'yearly', 'monthly', 'weekly', ]
df_display = df_display[cols]

# def highlight_yes(v):
#     if isinstance(v, str):
#         v = v.strip().lower()
#         if v == "yes":
#             return "background-color: #23a7e4"
#         if v == "no":
#             return "background-color: #991144"
#     return ""

st.dataframe(
    # df_display.style.map(highlight_yes),
    df_display,
    hide_index=True,
    width="content",
    height=600,
    column_config={
        "disease": st.column_config.Column("Disease", width=200),
        "description": st.column_config.Column("Description", width=600),
        'dis_abbrev': st.column_config.Column("Shortname", width=100), 
        'type': st.column_config.Column("Transm.", width=100),  
        'yearly': st.column_config.Column("Avail. yearly", width=100), 
        'monthly': st.column_config.Column("Avail. monthly", width=100), 
        'weekly': st.column_config.Column("Avail. weekly", width=100),
    }
)

st.text("Tip: This table is scrollable & sortable, see options in table's header")

