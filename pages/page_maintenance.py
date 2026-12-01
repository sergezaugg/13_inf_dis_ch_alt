#--------------------             
# Author : Serge Zaugg
# Description : Maintenance access to trigger re-download of data
#--------------------

import os
import streamlit as st
from streamlit import session_state as ss
from src.utils_dataprep import download_all_data

c1, c2 = st.columns([15, 50])
with c1:
    # display maintenance page if code match

    # dev_mode = st.text_input("🛠️ Maintenance access: enter code", value="", type="password") == st.secrets['maintenancecode']
    maintenance_code = os.getenv("MAINTENANCE_CODE")
    if not maintenance_code:
        maintenance_code = st.secrets["maintenancecode"]
    dev_mode = (st.text_input("🛠️ Maintenance access: enter code", value="", type="password") == maintenance_code)
        
    if dev_mode:
        with st.container(border=True, height = 400):    
            if st.button("🔄 Refresh data"):
                del ss["di_prep"]
                download_all_data.clear()
                st.rerun()

# with st.expander("Session state"):
#     # st.write(dict(st.session_state))
#     # st.write({k: v for k, v in st.session_state.items() if k.startswith("fig")})

