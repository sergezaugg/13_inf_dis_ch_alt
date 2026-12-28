# --------------------
# Author : Serge Zaugg
# Description : Data-analytic Functions (no plots and streamlit here)
# --------------------

from datetime import datetime

import pandas as pd
import streamlit as st
from streamlit import session_state as ss

@st.cache_data
def get_overview_df():
    """
    wrapper fun that combines information form multiple sources to a single df
    """
    a = (
        ss.df_weeks_all_concat.groupby(["temporal_type", "disease"])
        .size()
        .reset_index()
    )
    b = (
        ss.df_months_all_concat.groupby(["temporal_type", "disease"])
        .size()
        .reset_index()
    )
    c = (
        ss.df_years_all_concat.groupby(["temporal_type", "disease"])
        .size()
        .reset_index()
    )

    a["temporal_type"] = "Yes"
    b["temporal_type"] = "Yes"
    c["temporal_type"] = "Yes"

    # a.rename(columns={"temporal_type": "weekly"}, inplace=True)
    # b.rename(columns={"temporal_type": "monthly"}, inplace=True)
    # c.rename(columns={"temporal_type": "yearly"}, inplace=True)

    a = a.rename(columns={"temporal_type": "weekly"})
    b = b.rename(columns={"temporal_type": "monthly"})
    c = c.rename(columns={"temporal_type": "yearly"})

    a = a.drop(columns=[0], errors="ignore")
    b = b.drop(columns=[0], errors="ignore")
    c = c.drop(columns=[0], errors="ignore")

    d = a.merge(b, "outer", on="disease").merge(c, "outer", on="disease")

    d = d[
        [
            "disease",
            "yearly",
            "monthly",
            "weekly",
        ]
    ]
    df_overview = d.fillna("No")

    # merge-in metadata
    df_descript = pd.read_csv("resources/disease_description.txt", sep=",")
    df_overview = df_overview.merge(df_descript, "outer", on="disease")

    df_dis_cate = pd.read_csv("resources/disease_category.txt", sep=",")
    df_overview = df_overview.merge(df_dis_cate, "outer", on="disease")

    df_dis_abbr = pd.read_csv("resources/disease_abbrev.txt", sep=",")
    df_overview = df_overview.merge(df_dis_abbr, "outer", on="disease")

    return df_overview



