
import streamlit as st
import pandas as pd
import plotly.express as px
from database import get_connection


# --------------------------------------
# PAGE CONFIGURATION
# --------------------------------------

st.set_page_config(
    page_title="Ames Housing Analysis",
    page_icon="🏠",
    layout="wide"
)


# --------------------------------------
# PAGE TITLE
# --------------------------------------

st.title("What Happened?")

st.write(
    "An overview of historical home sales in Ames, Iowa, "
    "from 2006 through 2010."
)


# --------------------------------------
# LOAD DATA FROM POSTGRESQL
# --------------------------------------

@st.cache_data
def load_sales_by_year():

    connection = get_connection()

    query = """
        SELECT
            d.sale_year,
            COUNT(f.sale_id) AS number_of_sales,
            ROUND(AVG(f.sale_price), 2) AS average_sale_price
        FROM fact_home_sale f
        JOIN dim_date d
            ON f.date_id = d.date_id
        GROUP BY d.sale_year
        ORDER BY d.sale_year;
    """

    try:
        df = pd.read_sql_query(query, connection)
    finally:
        connection.close()

    return df


@st.cache_data
def load_neighborhood_sales():

    connection = get_connection()

    query = """
        SELECT
            d.sale_year,
            l.neighborhood,
            f.sale_price
        FROM fact_home_sale f
        JOIN dim_location l
            ON f.location_id = l.location_id
        JOIN dim_date d
            ON f.date_id = d.date_id
        WHERE f.sale_price IS NOT NULL
        ORDER BY
            l.neighborhood,
            d.sale_year;
    """

    try:
        df = pd.read_sql_query(query, connection)
    finally:
        connection.close()

    return df


@st.cache_data
def load_quality_sales():

    connection = get_connection()

    query = """
        SELECT
            sale_year,
            overall_qual,
            sale_price
        FROM ml_feature_table
        WHERE sale_price IS NOT NULL
        ORDER BY sale_year, overall_qual;
    """

    try:
        df = pd.read_sql_query(query, connection)
    finally:
        connection.close()

    return df


# --------------------------------------
# INTERACTIVE YEAR FILTER
# --------------------------------------

sales_data = load_sales_by_year()

available_years = sales_data["sale_year"].tolist()

selected_years = st.multiselect(
    "Filter by Sale Year",
    options=available_years,
    default=available_years
)


# Apply year filter to sales data

filtered_data = sales_data[
    sales_data["sale_year"].isin(selected_years)
]


# Load and filter neighborhood data

neighborhood_data = load_neighborhood_sales()

neighborhood_data = neighborhood_data[
    neighborhood_data["sale_year"].isin(selected_years)
]


# Load and filter quality data

quality_data = load_quality_sales()

quality_data = quality_data[
    quality_data["sale_year"].isin(selected_years)
]


# --------------------------------------
# CALCULATE NEIGHBORHOOD MEDIANS
# --------------------------------------

neighborhood_summary = (
    neighborhood_data
    .groupby("neighborhood")
    .agg(
        number_of_sales=("sale_price", "count"),
        median_sale_price=("sale_price", "median")
    )
    .reset_index()
)

neighborhood_summary = neighborhood_summary.sort_values(
    "median_sale_price",
    ascending=False
)


# --------------------------------------
# DISPLAY SUMMARY METRICS
# --------------------------------------

col1, col2 = st.columns(2)

with col1:

    st.metric(
        "Total Home Sales",
        f"{filtered_data['number_of_sales'].sum():,}"
    )


with col2:

    if not filtered_data.empty:

        overall_average = (
            filtered_data["average_sale_price"]
            * filtered_data["number_of_sales"]
        ).sum() / filtered_data["number_of_sales"].sum()

    else:
        overall_average = 0

    st.metric(
        "Overall Average Sale Price",
        f"${overall_average:,.0f}"
    )


# --------------------------------------
# CHART 1: AVERAGE SALE PRICE BY YEAR
# --------------------------------------

st.subheader("Historical Home Sale Price Trends")

st.caption(
    "Average recorded sale price for homes sold in each year."
)

fig = px.line(
    filtered_data,
    x="sale_year",
    y="average_sale_price",
    markers=True,
    labels={
        "sale_year": "Sale Year",
        "average_sale_price": "Average Sale Price ($)"
    }
)

fig.update_layout(
    yaxis_tickprefix="$",
    yaxis_tickformat=",.0f",
    xaxis_type="category"
)

st.plotly_chart(fig, use_container_width=True)


# --------------------------------------
# CHART 2: SALE PRICE BY OVERALL QUALITY
# --------------------------------------

st.subheader("Home Sale Price by Overall Quality")

st.caption(
    "Actual sale prices grouped by the overall quality rating "
    "of each home. Each point represents one home sale."
)

fig = px.strip(
    quality_data,
    x="overall_qual",
    y="sale_price",
    labels={
        "overall_qual": "Overall Quality Rating (1–10)",
        "sale_price": "Sale Price ($)"
    },
    hover_data=["sale_year"]
)

fig.update_layout(
    yaxis_tickprefix="$",
    yaxis_tickformat=",.0f",
    xaxis_dtick=1
)

fig.update_traces(
    marker=dict(
        opacity=0.45,
        size=6
    )
)

st.plotly_chart(fig, use_container_width=True)


# --------------------------------------
# CHART 3: MEDIAN SALE PRICE BY NEIGHBORHOOD
# --------------------------------------

st.subheader("Median Home Sale Price by Neighborhood")

st.caption(
    "Neighborhoods ranked from highest to lowest median sale price "
    "for the selected years."
)

chart_data = neighborhood_summary.sort_values(
    "median_sale_price",
    ascending=False
).copy()

fig = px.bar(
    chart_data,
    x="median_sale_price",
    y="neighborhood",
    orientation="h",
    title=None,
    labels={
        "median_sale_price": "Median Sale Price ($)",
        "neighborhood": "Neighborhood"
    },
    hover_data={
        "number_of_sales": True,
        "median_sale_price": ":$,.0f"
    }
)

fig.update_layout(
    height=800,
    xaxis_tickprefix="$",
    xaxis_tickformat=",.0f",
    yaxis={
        "categoryorder": "array",
        "categoryarray": chart_data["neighborhood"].tolist()
    },
    yaxis_autorange="reversed"
)

st.plotly_chart(fig, use_container_width=True)
