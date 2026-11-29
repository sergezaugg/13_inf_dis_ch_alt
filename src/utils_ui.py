#--------------------             
# Author : Serge Zaugg
# Description : define big UI elements plot rendering code here 
#--------------------

import streamlit as st
from streamlit import session_state as ss
import plotly.express as px
import altair as alt
import pandas as pd 
import numpy as np

# ---------------------------
# ui elements  

def ui_render_basic_facet_plot_page(data, key, plotfun):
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
    df_plot = data[data['dis_abbrev'].isin(sel_dis)]

    fig_a = plotfun(x = df_plot, xvar = "date",  n_facets = n_dis, outcome = selected_outcome, 
        labels = ss.labels, show_x_grid = False, facet_labels = True)
    
    with st.container(border=True):
        # st.plotly_chart(fig_a, use_container_width=True, key = "k_fig_a")
        st.altair_chart(fig_a, theme="streamlit", width="stretch")




    st.text("Tip: Select one or more diseases using the left sidebar.")  

          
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
    df_plot_wide = dat_wide[dat_wide['dis_abbrev'].isin(sel_dis)]

    # make plot with trend and data  
    fig_smo = make_plot_smo(df_plot = df_plot_wide, y_var1 = yvars[0], y_var2 = yvars[1], labels = ss.labels, n_facets = n_dis)

    # make plot with residuals
    # fig_res = make_plot_resid(df_wide = df_plot_wide, xvar = "date", outcome = yvars[2], labels = ss.labels, n_facets = n_dis)
    fig_res = make_plot_resid(df_wide = df_plot_wide, xvar = "date", outcome = yvars[2], labels = ss.labels, n_facets = n_dis)




    # seasonality plot 
    fig_seas = make_lineplot_all_by_disease(x = df_plot_wide, xvar = seasonality, col_var = "year", 
        n_facets = n_dis, outcome = yvars[0], 
        labels = ss.labels, show_x_grid = False,
        facet_labels = True)



    with st.container(border=True):

        st.markdown(left_title, unsafe_allow_html=True)
        
        c0, c1 = st.columns([8,8])
        with c0:
            tab1, tab2, tab3 = st.tabs(["Values", "", ""], width="stretch", default="Values")
            with tab1:
                # st.plotly_chart(fig_smo, use_container_width=True, key = "two_steps_smo")
                # new 
                st.altair_chart(fig_smo, theme="streamlit", width="stretch")

        with c1:   
            tab1, tab2, tab3 = st.tabs(["", "Seasonality", "Residuals"], width="stretch", default="Seasonality")
            with tab2:
                # st.plotly_chart(fig_seas, use_container_width=True, key = "two_steps_seasonality_2")
                st.altair_chart(fig_seas, theme="streamlit", width="stretch")

            with tab3:
                # st.plotly_chart(fig_res, use_container_width=True, key = "two_steps_residuals_2")
                st.altair_chart(fig_res, theme="streamlit",  width="stretch")
           
    st.text("Tip: Select one or more diseases using the left sidebar.")


def ui_render_landing_page(df_trend, df_age, key, height, width, col_tit, use_contw, facet_col_spacing, y_var1, y_var2):
    """ 
    render the landing page 
    """

    fig_bar  = make_data_age_barplot(df_age, height)
    fig_grid = make_mini_trend_plot_grid(df_trend, height, width, facet_col_spacing, y_var1, y_var2)

    c0, c1 = st.columns([2,9], border =True)
    with c0:
        st.text(col_tit[0])
        st.plotly_chart(fig_bar, use_container_width=False, key = "landing_barplot_" + key, 
            config={
                "displayModeBar": False,  # Hide toolbar
                "scrollZoom": False,      # Disable scroll zoom
            },
        )
    with c1:
        st.text(col_tit[1])
        st.altair_chart(fig_grid, theme="streamlit", width="stretch", key = "landing_gridplot_" + key, )


# ---------------------------
# plots

@st.cache_data(show_spinner="Creating plots")
def make_lineplot_all_by_disease(x, xvar, col_var, n_facets, outcome,labels, facet_labels, show_x_grid):
    """
    Faceted time-series plots using Altair.
    One row per disease, coloured by col_var.
    """

    # -----------------------------------------
    # Prepare data
    # -----------------------------------------

    x = x.sort_values(
        ["disease", col_var, xvar]
    ).copy()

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
                f"{xvar}:T",
                title=x_title,
                axis=alt.Axis(
                    grid=show_x_grid,
                    # gridColor=colrs_grid[0],
                    gridOpacity=0.5,
                    domain=True,
                    domainWidth=1.8,
                    tickWidth=1.8,
                    ticks=True,
                    labelFontSize=11,
                    titleFontSize=14
                )
            ),

            y=alt.Y(
                f"{outcome}:Q",
                title=y_title,
                scale=alt.Scale(domainMin=0),
                axis=alt.Axis(
                    grid=True,
                    # gridColor=colrs_grid[0],
                    gridOpacity=0.5,
                    domain=True,
                    domainWidth=1.8,
                    tickWidth=1.8,
                    titleFontSize=14
                )
            ),

            color=alt.Color(
                f"{col_var}:N",
                title=color_title
            ),

            detail=alt.Detail(
                "disease:N"
            ),

            tooltip=[
                alt.Tooltip("disease:N", title="Disease"),
                alt.Tooltip(f"{xvar}:T", title=x_title),
                alt.Tooltip(f"{col_var}:N", title=color_title),
                alt.Tooltip(f"{outcome}:Q", title=y_title, format=".2f")
            ]
        )
        .properties(
            height=150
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
            strokeWidth=1
        )
    )

    return chart


@st.cache_data(show_spinner="Creating plots")
def make_barplot_by_disease_dense_wrapped(
    x, xvar, n_facets, outcome, labels, facet_labels, show_x_grid
):
    """
    Bar plots by disease, wrapped into 3 columns.
    """

    x = x.sort_values(["disease", xvar]).copy()

    chart = (
        alt.Chart(x)
        .mark_bar()
        .encode(
            x=alt.X(
                f"{xvar}:T",
                title=labels.get(xvar, xvar),
                axis=alt.Axis(
                    format="%Y",
                    grid=show_x_grid,
                    labelAngle=0
                )
            ),
            y=alt.Y(
                f"{outcome}:Q",
                title=labels.get(outcome, outcome),
                scale=alt.Scale(domainMin=0),
                axis=alt.Axis(grid=True)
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
            strokeWidth=1
        )
    )

    return chart


@st.cache_data(show_spinner="Creating plots")
def make_plot_resid(df_wide, xvar, outcome, labels, n_facets):
    """
    Faceted residual plots using Altair.
    One row per disease, with a horizontal zero reference line.
    """

    # -----------------------------------------
    # Prepare data
    # -----------------------------------------

    df = df_wide[
        ["disease", xvar, outcome]
    ].copy()

    df[xvar] = pd.to_datetime(df[xvar])

    # -----------------------------------------
    # X-axis limits
    # -----------------------------------------

    x_min = df[xvar].min()
    x_max = df[xvar].max()

    margin = (x_max - x_min) * 0.03

    x_domain = [
        x_min - margin,
        x_max + margin
    ]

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
                axis=alt.Axis(
                    grid=False,
                    domain=True,
                    domainWidth=1.8,
                    tickWidth=1.8,
                    ticks=True,
                    labelFontSize=11,
                    titleFontSize=14
                )
            ),

            y=alt.Y(
                f"{outcome}:Q",
                title=labels.get(outcome, outcome),
                # scale=alt.Scale(zero=True),
                axis=alt.Axis(
                    grid=True,
                    # gridColor=colrs_grid[0],
                    gridOpacity=0.5,
                    domain=True,
                    domainWidth=1.8,
                    tickWidth=1.8,
                    titleFontSize=14
                )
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
            height=150
        )
    )

    # -----------------------------------------
    # Zero reference line
    # -----------------------------------------

    zero_line = (
        alt.Chart(
            pd.DataFrame({"zero": [0]})
        )
        .mark_rule(
            # color=colrs[2],
            strokeWidth=2
        )
        .encode(
            y="zero:Q"
        )
    )

    # -----------------------------------------
    # Layer and facet
    # -----------------------------------------

    chart = (
    alt.layer(
        line,
        # zero_line,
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
        strokeWidth=1
    )
   
    )

    return chart


@st.cache_data(show_spinner="Creating plots")
def make_plot_smo(df_plot, y_var1, y_var2, labels, n_facets):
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

    x_domain = [
        x_min - margin,
        x_max + margin
    ]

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
                axis=alt.Axis(
                    grid=False,
                    domain=True,
                    domainWidth=1.8,
                    tickWidth=1.8,
                    ticks=True,
                    labelFontSize=11,
                    titleFontSize=14
                )
            ),

            y=alt.Y(
                f"{new_outcome_name}:Q",
                title=labels.get(
                    new_outcome_name,
                    labels.get(y_var1, None)
                ),
                scale=alt.Scale(domainMin=0),
                axis=alt.Axis(
                    grid=True,
                    domain=True,
                    domainWidth=1.8,
                    tickWidth=1.8,
                    # gridColor=colrs_grid[0],
                    gridOpacity=0.5,
                    titleFontSize=14
                )
            ),

            color=alt.Color(
                "measure:N",
                title=None,
                scale=alt.Scale(
                    domain=[y_var1, y_var2],
                    # range=[colrs[1], colrs[2]]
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
            height=150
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
        .configure_facet(
            spacing=60
        )
        .configure_view(
            stroke="#888888",
            strokeWidth=1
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

    # Approximate Plotly's relative facet spacing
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
                    domain=True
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
                    domain=True
                )
            ),
            color=alt.Color(
                "measure:N",
                scale=alt.Scale(
                    domain=["Data", "Trend"],
                    # range=[colrs[1], colrs[2]]
                ),
                legend=alt.Legend(
                    title=None,
                    orient="top",
                    direction="horizontal",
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
            color="green",
            strokeWidth=2,
            strokeDash=[2, 3]
        )
        .encode(
            x=alt.datum(pd.to_datetime(ss.ref_date))
        )
    )

    # Layer and facet
    chart = (
        alt.layer(
            lines,
            ref_line,
            data=df_plot
        )

        .facet(
            facet=alt.Facet(
                "disease:N",
                title=None,
                header=alt.Header(
                    labelFontSize=12,
                    labelFontWeight="bold",
                    labelPadding=5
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
            strokeWidth=1
        )
    )

    return chart


@st.cache_data(show_spinner="Creating plots")
def make_data_age_barplot(df_plot, height):
    """
    df_plot : A data frame that has exactly one row per disease
    and at least the columns 'dis_abbrev' and 'days_elapsed'
    """
    df_bar_plot = df_plot.sort_values('dis_abbrev', ascending=False)
    labels = {"days_elapsed" :  "Data age [days]",}
    fig_bar = px.bar(
        data_frame=df_bar_plot,
        x='days_elapsed',
        y='dis_abbrev',
        color='days_elapsed',
        height=height,
        orientation="h",
        labels=labels,
        color_continuous_scale='bluered',
        range_color=[0, 150],  # fixed mapping: 0–365 days
        )   
    fig_bar.update_xaxes(range=[0, 200])
    fig_bar.update_yaxes(showline = True, linewidth=1.8, mirror=True, title_text=None,)
    fig_bar.update_xaxes(showline = True, linewidth=1.8, mirror=True, )
    fig_bar.update_traces(width=0.5)
    fig_bar.update_coloraxes(showscale=False)
    fig_bar.update_layout(margin=dict(l=50, r=10, t=10, b=40))
    return fig_bar

