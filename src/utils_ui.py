#--------------------             
# Author : Serge Zaugg
# Description : define big UI elements plot rendering code here 
#--------------------

import streamlit as st
from streamlit import session_state as ss
import altair as alt
import pandas as pd 
import numpy as np

# ---------------------------
# ui elements  

def ui_render_landing_page(df_trend, df_age, key, height , width, col_tit, facet_col_spacing, y_var1, y_var2):
    """ 
    render the landing page 
    """

    fig_bar  = make_data_age_barplot(df_age, height)

    fig_grid = make_mini_trend_plot_grid(df_trend, height, 0.95*width, facet_col_spacing, y_var1, y_var2)

    c0, c1 = st.columns([2,9], border =True)
    with c0:
        st.text(col_tit[0])
        st.altair_chart(fig_bar, theme="streamlit", width="stretch",  key = "landing_barplot_" + key,  )

    with c1:
        st.text(col_tit[1])
        st.altair_chart(fig_grid, theme="streamlit", width="stretch", key = "landing_gridplot_" + key, )
        
def ui_render_ma_resid_page(dat_wide, key, left_title, seasonality):
    """
    """
    with st.sidebar:
        # select outcome and diseases via form
        with st.form(key="sel_outcome_0"):
            selected_outcome = st.radio("Select outcome", options = ["Incidence", "Count"], index=0, key = key + "sel_outcome_1", 
                persist_state = "session", horizontal=True,)
    
            opt_disea = dat_wide['dis_abbrev'].unique().tolist()
            sel_dis = st.multiselect("Select diseases", options=opt_disea, default=opt_disea[0:2], 
                max_selections=10, key = key + "disease_form1")
            submitted = st.form_submit_button("Render plots", key = key + "disease_form2")

    # temp 
    if selected_outcome == "Incidence": 
        yvars = ["incValue", "incValue_ma", "incValue_residuals"]     
    if selected_outcome == "Count":
        yvars = ["value", "value_ma", "value_residuals"]

    n_dis = len(sel_dis)

    if n_dis <= 0:
        st.warning('Please select at least one disease', width = 350)
        st.stop()

    df_plot_wide = dat_wide[dat_wide['dis_abbrev'].isin(sel_dis)]

    # make plot with trend and data  
    fig_smo = make_plot_smo(df_plot = df_plot_wide, y_var1 = yvars[0], y_var2 = yvars[1], labels = ss.labels)

    # make plot with residuals
    fig_res = make_plot_resid(df_wide = df_plot_wide, xvar = "date", outcome = yvars[2], labels = ss.labels)

    # seasonality plot 
    fig_seas = make_lineplot_all_by_disease(x = df_plot_wide, xvar = seasonality, col_var = "year", 
        outcome = yvars[0], 
        labels = ss.labels, 
        facet_labels = True)

    with st.container(border=True):

        st.markdown(left_title, unsafe_allow_html=True)
        
        c0, c1 = st.columns([8,8])
        with c0:
            tab1, tab2, tab3 = st.tabs(["Values", "", ""], width="stretch", default="Values")
            with tab1:
                st.altair_chart(fig_smo, theme="streamlit", width="stretch")

        with c1:   
            tab1, tab2, tab3 = st.tabs(["", "Seasonality", "Residuals"], width="stretch", default="Seasonality")
            with tab2:
                st.altair_chart(fig_seas, theme="streamlit", width="stretch")
            with tab3:
                st.altair_chart(fig_res, theme="streamlit",  width="stretch")
           
    st.caption("Tip: Select one or more diseases using the left sidebar.")
    st.caption("Tip: With mouse Zoom (wheel) and pan (left-click-drag), double-click to reset.")

def ui_render_basic_facet_plot_page(data, key):
    """
    """
    with st.sidebar:
        # select via form
        with st.form(key="disease_form0"):    
            radio_labels = {"incValue" : "Incidence", "value" : "Count", }
            selected_outcome = st.radio("Select outcome", options = radio_labels.keys(), index=0, key = key + "sel_outcome_", 
                persist_state = "session", horizontal=True, 
                format_func=lambda x: radio_labels[x],
                )
    
            opt_disea = data['dis_abbrev'].unique().tolist()
            sel_dis = st.multiselect("Select diseases", options=opt_disea, default=opt_disea[0:6], key = key + "disease_form1")
            submitted = st.form_submit_button("Render plots", key = key + "disease_form2")

    # apply user selection upon user's confirmation
    n_dis = len(sel_dis)

    if n_dis <= 0:
        st.warning('Please select at least one disease', width = 350)
        st.stop()


    df_plot = data[data['dis_abbrev'].isin(sel_dis)]

    fig_a = make_barplot_by_disease_dense_wrapped(x = df_plot, xvar = "date",  
        outcome = selected_outcome, 
        labels = ss.labels, show_x_grid = False, facet_labels = True)
    
    with st.container(border=True):
        st.altair_chart(fig_a, theme="streamlit", width="stretch")

    st.caption("Tip: Select one or more diseases using the left sidebar.")  

# ---------------------------
# plots for ui_render_landing_page

@st.cache_data(show_spinner="Creating plots")
def make_data_age_barplot(df_plot, height):

    df = df_plot.sort_values("dis_abbrev", ascending=False).copy()

    chart = (
        alt.Chart(df)
        .mark_bar(size=16)
        .encode(
            x=alt.X(
                "days_elapsed:Q",
                title="Data age [days]",
                scale=alt.Scale(domain=[0, 200], clamp=True),
                axis=alt.Axis(
                    domain=True,
                    domainWidth=1.8,
                    tickSize=5,
                ),
            ),
            y=alt.Y(
                "dis_abbrev:N",
                title=None,
                sort=alt.SortField(
                    field="dis_abbrev",
                    order="descending"
                ),
              
            ),
          
            tooltip=[
                "dis_abbrev:N",
                "days_elapsed:Q",
            ],
        )
        .properties(
            width=30,
            height=height*1.5
        )
        .configure_view(
            stroke="#888888",
            strokeWidth=2
        )
    )

    return chart

@st.cache_data(show_spinner="Creating plots")
def make_mini_trend_plot_grid(df_plot, height, width, facet_col_spacing, y_var1, y_var2):
    """
    Make trend grid plots for the landing page.

    df_plot: wide-format DataFrame containing date, disease,
             y_var1 and y_var2.
    """

    # Keep only required variables
    df_plot = df_plot[
        ["disease", "date", y_var1, y_var2]
    ].copy()

    # Reshape to long format
    df_plot = df_plot.melt(
        id_vars=["disease", "date"],
        value_vars=[y_var1, y_var2],
        var_name="measure",
        value_name="resp_var"
    )

    # Rename measures for the legend
    df_plot["measure"] = df_plot["measure"].map({
        y_var1: "Data",
        y_var2: "Trend"
    })

    n_cols = 4
    n_facets = df_plot["disease"].nunique()
    n_rows = max(1, int(np.ceil(n_facets / n_cols)))

    total_width = width #or 1200
    total_height = height or 400

    facet_width = max(100, int(total_width / n_cols))
    facet_height = max(50, int(total_height / n_rows))

    # relative facet spacing
    spacing_px = max(5, int(facet_col_spacing * facet_width))

    # Main line chart
    lines = (
        alt.Chart()
        .mark_line(strokeWidth=3)
        .encode(
            x=alt.X(
                "date:T",
                title=None,
                axis=alt.Axis(
                    grid=False,
                    labels=False,
                    ticks=False,
                    domain=False
                )
            ),
            y=alt.Y(
                "resp_var:Q",
                title=None,
                scale=alt.Scale(zero=True),
                axis=alt.Axis(
                    grid=False,
                    labels=True,
                    ticks=True,
                    domain=False
                )
            ),
            color=alt.Color(
                "measure:N",
                scale=alt.Scale(
                    domain=["Data", "Trend"],
                ),
                legend=alt.Legend(
                    title=None,
                    orient="right",
                    direction="vertical",
                    labelFontSize=14
                )
            ),
            tooltip=[
                alt.Tooltip("disease:N"),
                alt.Tooltip("date:T"),
                alt.Tooltip("measure:N"),
                alt.Tooltip("resp_var:Q", format=".2f")
            ]
        )
        .properties(
            width=facet_width,
            height=facet_height
        )
    )




    # Reference date
    ref_line = (
        alt.Chart()
        .mark_rule(
            strokeWidth=1,
            strokeDash=[3, 3]
        )
        .encode(
            x=alt.datum(pd.to_datetime(ss.ref_date)),
            color=alt.value("#666A74")
        )
    )


    ref_text = (
        alt.Chart()
        .mark_text(
            text="Ref",
            color="#666A74",
            font="Inter",
            fontSize=12,
            fontWeight="normal",
            align="center",
            dx=0,
            dy=-15
        )
        .encode(
            x=alt.datum(pd.to_datetime(ss.ref_date)),
            y=alt.value(5)
        )
    )




    # Layer and facet
    chart = (
        alt.layer(
            lines,
            ref_line,
            ref_text,
            data=df_plot
        )

        .facet(
            facet=alt.Facet(
                "disease:N",
                title=None,
                header=alt.Header(
                    labelFontSize=12,
                    labelFontWeight="bold",
                    labelPadding=0
                )
            ),
            columns=n_cols
        )

        .resolve_scale(
            x="shared",
            y="independent"
        )
     
        .configure_facet(
            spacing=spacing_px
        )
        .configure_view(
            stroke="#888888",
            strokeWidth=2
        )
        
    )

    return chart



@st.cache_data(show_spinner="Creating plots")
def make_mini_trend_single_plot(df_plot, height, width, y_var1, y_var2, tit):
   
    # Keep only required variables
    df_plot = df_plot[["disease", "date", y_var1, y_var2]].copy()

    # Reshape to long format
    df_plot = df_plot.melt(
        id_vars=["disease", "date"],
        value_vars=[y_var1, y_var2],
        var_name="measure",
        value_name="resp_var"
    )

    # Rename measures for the legend
    df_plot["measure"] = df_plot["measure"].map({
        y_var1: "Data",
        y_var2: "Trend"
    })

    y_max = df_plot["resp_var"].max() * 1.2

    # Main line chart
    lines = (
        alt.Chart()
        .mark_line(strokeWidth=3)
        .encode(
            x=alt.X(
                "date:T",
                title=None,
                axis=alt.Axis(
                    grid=False,
                    labels=False,
                    ticks=True,
                    domain=False,
                    # minExtent=50,
                    # maxExtent=50
                )
           
            ),
            y=alt.Y(
                "resp_var:Q",
                title=None,
                scale=alt.Scale(zero=True, domainMax=y_max),
                axis=alt.Axis(
                    grid=False,
                    labels=True,
                    ticks=True,
                    domain=False,
                    minExtent=30,
                    maxExtent=30
                )
            ),
            color=alt.Color(
                "measure:N",
                scale=alt.Scale(domain=["Data", "Trend"],),
                legend=None
            ),
            tooltip=[
                alt.Tooltip("disease:N"),
                alt.Tooltip("date:T"),
                alt.Tooltip("measure:N"),
                alt.Tooltip("resp_var:Q", format=".2f")
            ]
        )
    )

    # Reference date
    ref_line = (
        alt.Chart()
        .mark_rule(
            strokeWidth=1,
            strokeDash=[3, 3]
        )
        .encode(
            x=alt.datum(pd.to_datetime(ss.ref_date)),
            color=alt.value("#666A74")
        )
    )

    # Layer and facet
    chart = (
        alt.layer(
            lines,
            ref_line,
            data=df_plot
        )
         .properties(
            width=width,
            height=height,
            title=alt.TitleParams(
                text=tit,
                anchor="middle",
                fontSize=14,
                offset=5
                ))
        .configure(
                axis=alt.Axis(
                    labelPadding=2,
                    titlePadding=2,
                    tickSize=2
                ),
                padding={
                    "left": 0,
                    "right": 0,
                    "top": 0,
                    "bottom": 0
                },
                # background="#C23232"
            )
        .configure_view(
            stroke="#888888",
            strokeWidth=1.2
        )
       
        
    )

    return chart



# ---------------------------
# plots for ui_render_ma_resid_page

@st.cache_data(show_spinner="Creating plots")
def make_plot_smo(df_plot, y_var1, y_var2, labels):
    """
    Faceted time-series plots using Altair.
    One row per disease, two measures per panel.
    """

    # -----------------------------------------
    # Prepare data
    # -----------------------------------------

    new_outcome_name = y_var1 + "_long"

    df_plot = df_plot[
        ["disease", "date", y_var1, y_var2]
    ].copy()

    df_plot["date"] = pd.to_datetime(df_plot["date"])

    df_long = df_plot.melt(
        id_vars=["disease", "date"],
        value_vars=[y_var1, y_var2],
        var_name="measure",
        value_name=new_outcome_name
    )

    # -----------------------------------------
    # Axis limits
    # -----------------------------------------

    x_min = df_long["date"].min()
    x_max = df_long["date"].max()

    margin = (x_max - x_min) * 0.03

    x_domain = [x_min - margin, x_max + margin]

    # -----------------------------------------
    # Scatter / line chart
    # -----------------------------------------

    points = (
        alt.Chart(df_long)
        .mark_line(
            strokeWidth=2
        )
        .encode(

            x=alt.X(
                "date:T",
                title=labels.get("date", "Date"),
                scale=alt.Scale(domain=x_domain),
            ),

            y=alt.Y(
                f"{new_outcome_name}:Q",
                title=labels.get(
                    new_outcome_name,
                    labels.get(y_var1, None)
                ),
                scale=alt.Scale(
                    # domainMin=0,
                    zero=False,
                    padding=10
                ),
            ),

            color=alt.Color(
                "measure:N",
                title=None,
                scale=alt.Scale(
                    domain=[y_var1, y_var2],
                ),
                legend=None
            ),

            tooltip=[
                alt.Tooltip("disease:N", title="Disease"),
                alt.Tooltip("date:T", title="Date"),
                alt.Tooltip("measure:N", title="Measure"),
                alt.Tooltip(
                    f"{new_outcome_name}:Q",
                    title="Value",
                    format=".2f"
                )
            ]
        )
        .properties(
            height=150,
            width = 530
        )

    )

    # -----------------------------------------
    # Faceting
    # -----------------------------------------

    chart = (
        points
        .facet(
            row=alt.Facet(
                "disease:N",
                title=None,
                header=alt.Header(
                    labelFontSize=16,
                    labelFontWeight="bold",
                    labelAngle=-90,
                    labelPadding=12,
                    orient="right"
                )
            )
        )
        .resolve_scale(
            x="shared",
            y="independent"
        )
        .configure_facet(spacing=60)
        .configure_view(
            stroke="#888888",
            strokeWidth=2
        )   
        .interactive(bind_y=False)   
    )

    return chart

@st.cache_data(show_spinner="Creating plots")
def make_lineplot_all_by_disease(x, xvar, col_var, outcome, labels, facet_labels):
    """
    Faceted time-series plots using Altair.
    One row per disease, coloured by col_var.
    """

    # -----------------------------------------
    # Prepare data
    # -----------------------------------------

    x = x.sort_values(["disease", col_var, xvar]).copy()

    # -----------------------------------------
    # axis limits
    # -----------------------------------------

    x_min = x[xvar].min()
    x_max = x[xvar].max()
    margin = (x_max - x_min) * 0.03
    x_domain = [x_min - margin, x_max + margin]

    # -----------------------------------------
    # Axis titles
    # -----------------------------------------

    x_title = labels.get(xvar, xvar)
    y_title = labels.get(outcome, outcome)
    color_title = labels.get(col_var, col_var)

    # -----------------------------------------
    # Line plot with markers
    # -----------------------------------------

    chart = (
        alt.Chart(x)
        .mark_line(
            point=alt.OverlayMarkDef(
                filled=True,
                size=25
            ),
            strokeWidth=2
        )
        .encode(

            x=alt.X(
                f"{xvar}:Q",
                title=x_title,
                scale=alt.Scale(domain=x_domain),
            ),

            y=alt.Y(
                f"{outcome}:Q",
                title=y_title,
                scale=alt.Scale(
                    # domainMin=0,
                    zero=False,
                    padding=10
                ),
            ),

            color=alt.Color(
                f"{col_var}:N",
                title=color_title
            ),

            detail=alt.Detail(
                "disease:N"
            ),

         
        )
        .properties(
            height=150,
            width = 470
        )
    )

    # -----------------------------------------
    # Faceting
    # -----------------------------------------

    chart = (
        chart
        .facet(
            row=alt.Facet(
                "disease:N",
                title=None,
                header=alt.Header(
                    labels=facet_labels,
                    labelFontSize=16,
                    labelFontWeight="bold",
                    labelAngle=-90,
                    labelPadding=12,
                    orient="right"
                )
            )
        )
        .resolve_scale(
            x="shared",
            y="independent",
            color="shared"
        )
        .configure_facet(
            spacing=60
        )
        .configure_view(
            stroke="#888888",
            strokeWidth=2
        )
        # allow horiz zoom
        .interactive(bind_y=False)   
    )

    return chart

@st.cache_data(show_spinner="Creating plots")
def make_plot_resid(df_wide, xvar, outcome, labels):
    """
    Faceted residual plots using Altair.
    One row per disease, with a horizontal zero reference line.
    """

    # -----------------------------------------
    # Prepare data
    # -----------------------------------------

    df = df_wide[["disease", xvar, outcome]].copy()

    df[xvar] = pd.to_datetime(df[xvar])

    # -----------------------------------------
    # X-axis limits
    # -----------------------------------------

    x_min = df[xvar].min()
    x_max = df[xvar].max()

    margin = (x_max - x_min) * 0.03

    x_domain = [x_min - margin, x_max + margin]

    # -----------------------------------------
    # Residual time series
    # -----------------------------------------

    line = (
        alt.Chart(df)
        .mark_line(
            # color=colrs[1],
            strokeWidth=2
        )
        .encode(

            x=alt.X(
                f"{xvar}:T",
                title=labels.get(xvar, xvar),
                scale=alt.Scale(domain=x_domain),
            
            ),

            y=alt.Y(
                f"{outcome}:Q",
                title=labels.get(outcome, outcome),
                scale=alt.Scale(
                    # domainMin=0,
                    zero=False,
                    padding=10
                ),
              
            ),

            tooltip=[
                alt.Tooltip("disease:N", title="Disease"),
                alt.Tooltip(f"{xvar}:T", title="Date"),
                alt.Tooltip(
                    f"{outcome}:Q",
                    title="Residual",
                    format=".2f"
                )
            ]
        )
        .properties(
            height=150,
            width = 530
        )
    )

    # -----------------------------------------
    # Layer and facet
    # -----------------------------------------

    chart = (
    alt.layer(
        line,
        data=df
    )
    .facet(
        row=alt.Facet(
            "disease:N",
            title=None,
            header=alt.Header(
                labelFontSize=16,
                labelFontWeight="bold",
                labelAngle=-90,
                labelPadding=12,
                orient="right"
            )
        )
    )
    .resolve_scale(
        x="shared",
        y="independent"
    )
    .configure_facet(spacing=60)
    .configure_view(
        stroke="#888888",
        strokeWidth=2
    )
    .configure_axis(
        domain=False
    )
    # allow horiz zoom
    .interactive(bind_y=False)   
   
    )

    return chart

# ---------------------------
# plots for ui_render_basic_facet_plot_page

@st.cache_data(show_spinner="Creating plots")
def make_barplot_by_disease_dense_wrapped(x, xvar, outcome, labels, facet_labels, show_x_grid):
    """
    Bar plots by disease, wrapped into 3 columns.
    """

    x = x.sort_values(["disease", xvar]).copy()

    # -----------------------------------------
    # axis limits
    # -----------------------------------------

    x_min = x[xvar].min()
    x_max = x[xvar].max()
    margin = (x_max - x_min) * 0.03
    x_domain = [x_min - margin, x_max + margin]
    

    chart = (
        alt.Chart(x)
        .mark_bar(size=10)
        .encode(

            x=alt.X(
                f"{xvar}:T",
                title=labels.get(xvar, xvar),
                scale=alt.Scale(domain=x_domain),
                axis=alt.Axis(
                    format="%Y",
                    tickCount="year",
                    grid=show_x_grid,
                    labelAngle=-90
                )
            ),

            y=alt.Y(
                f"{outcome}:Q",
                title=labels.get(outcome, outcome),
                axis=alt.Axis(grid=True),
                scale=alt.Scale(
                    domainMin=0,
                    zero=False,
                    padding=5
                ),
            ),

            tooltip=[
                alt.Tooltip("disease:N"),
                alt.Tooltip(f"{xvar}:T"),
                alt.Tooltip(f"{outcome}:Q")
            ]
        )
        .properties(
            width=250,
            height=90
        )
        .facet(
            facet=alt.Facet(
                "disease:N",
                title=None,
                header=alt.Header(
                    labels=facet_labels,
                    labelFontSize=14,
                    labelFontWeight="bold",
                    labelPadding=10
                )
            ),
            columns=4
        )
        .resolve_scale(
            x="shared",
            y="independent"
        )
        .configure_facet(
            spacing=20
        )
        .configure_view(
            stroke="#888888",
            strokeWidth=2
        )
    )

    return chart

