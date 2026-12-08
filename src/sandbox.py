#--------------------             
# Author : Serge Zaugg
# Description : misc stuff
#--------------------



# my routine 
# ruff check . --select I --fix  # Import sorting
# ruff check . --select F --fix  # Unused imports, undefined variables
# ruff format --check . 
# ruff format . 



# just re-format
# ruff format --check app.py
# ruff format my_script.py

# chek and fix all problems
# ruff check . 
# ruff check . --fix

# check imports 
# ruff check app.py --select I 
# ruff check app.py --select I --fix
# ruff check . --select I --fix
# 
# ruff rule SIM118




import pandas as pd
import streamlit as st
from streamlit import session_state as ss

from src.utils_dataprep import download_all_data




# # download and perp once
# di_downloded = download_all_data()
# di_downloded
# di_downloded[0].keys()
# di_downloded[0]['YELLOWFEVER_oblig']


# import pickle

# # download and perp once
# di_downloded = download_all_data()

# # Save
# with open("temp/bag_data.pkl", "wb") as f:
#     pickle.dump(di_downloded, f)

# # Reload
# with open("temp/bag_data.pkl", "rb") as f:
#     di_reloded = pickle.load(f)


# len(di_downloded)
# len(di_reloded)

# di_data, data_version, n_files, ts_downl = di_downloded
# di_data, data_version, n_files, ts_downl = di_reloded

# di_data.keys()
# di_data['BOTULISM_oblig'].shape



