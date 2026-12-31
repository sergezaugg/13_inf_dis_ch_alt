# --------------------
# Author : Serge Zaugg
# Description : Maintenance access to trigger re-download of data
# --------------------

import os

import streamlit as st
from streamlit import session_state as ss

from swidis_dataprep import prepare_swidis_data as prepare_swidis_data_raw
prepare_swidis_data = st.cache_data(prepare_swidis_data_raw)

st.write("Deployment mode: ", ss.DEPLOY_MODE)

# classic streamlit deploy : download and pre-process 
if ss.DEPLOY_MODE == "direct":
    maintenance_code = os.getenv("MAINTENANCE_CODE")
    c1, c2 = st.columns([15, 50])
    with c1:
        # display maintenance page if code matches
        if not maintenance_code:
            maintenance_code = st.secrets["maintenancecode"]
        dev_mode = (st.text_input("🛠️ Maintenance access: enter code", value="", type="password")== maintenance_code)
        if dev_mode:
            with st.container(border=True, height=400):
                if st.button("🔄 Refresh data"):
                    del ss["di_prep"]
                    prepare_swidis_data.clear()
                    st.rerun()
else:
    st.caption("With " + ss.DEPLOY_MODE + " maintenance in not applicable")                  
