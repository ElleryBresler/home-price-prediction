import streamlit as st
import pandas as pd
import joblib
from pathlib import Path
from database import get_connection

# --------------------------------------
# LOAD SAVED GRADIENT BOOSTING MODEL
# --------------------------------------

PROJECT_DIR = Path(__file__).resolve().parents[2]

MODEL_PATH = (
    PROJECT_DIR
    / "model"
    / "gradient_boosting_model.joblib"
)


@st.cache_resource
def load_model():

    saved_model = joblib.load(MODEL_PATH)

    return saved_model


saved_model = load_model()

model = saved_model["model"]
feature_columns = saved_model["feature_columns"]
test_mae = saved_model["test_mae"]

# --------------------------------------
# PAGE CONFIGURATION
# --------------------------------------

st.set_page_config(
    page_title="Pricing Recommendations",
    page_icon="🏠",
    layout="wide"
)

# --------------------------------------
# PAGE TITLE
# --------------------------------------

st.title("What Should We Do?")

st.write(
    "Use the model's findings to make more informed home pricing "
    "decisions. Explore the factors that influence sale prices and "
    "estimate a potential sale price for a property."
)

# --------------------------------------
# PRICING RECOMMENDATIONS
# --------------------------------------

st.header("Pricing Recommendations")

st.subheader("1. Prioritize Overall Property Quality")

st.write(
    "Overall quality accounts for approximately 54.9% of the "
    "Gradient Boosting model's feature importance. Realtors and "
    "homeowners should pay close attention to the property's "
    "overall condition and quality when evaluating its potential "
    "market value."
)

st.subheader("2. Consider Above-Ground Living Space")

st.write(
    "Above-ground living area represents approximately 21.0% "
    "of the model's feature importance. Square footage is another "
    "important factor to consider when developing a listing price."
)

st.subheader("3. Use the Model as a Pricing Starting Point")

st.write(
    "The model's test MAE is approximately $22,079. This means "
    "its predictions differ from actual sale prices by about "
    "$22,079 on average. Homeowners and real estate professionals "
    "should use the estimate alongside comparable sales and "
    "current market information."
)

# --------------------------------------
# MODEL LIMITATIONS
# --------------------------------------

st.header("Understanding the Model's Limitations")

st.warning(
    "This model was trained using historical Ames, Iowa home sales "
    "from 2006–2010. Housing market conditions, interest rates, "
    "and neighborhood values change over time. Its predictions "
    "should not be treated as current appraisals or guaranteed "
    "sale prices."
)


# --------------------------------------
# HOME PRICE PREDICTION CALCULATOR
# --------------------------------------

st.header("Home Price Prediction Calculator")

st.write(
    "Enter a property's characteristics to estimate its historical "
    "sale price using the Gradient Boosting model."
)

st.info(
    "This calculator uses historical Ames, Iowa data from 2006–2010. "
    "It is intended to demonstrate the model, not estimate current "
    "market values."
)


# Load neighborhood and demographic information
@st.cache_data
def load_neighborhoods():

    connection = get_connection()

    query = """
        SELECT DISTINCT
            neighborhood,
            median_household_income,
            population,
            bachelors_degree_count
        FROM dim_location
        ORDER BY neighborhood;
    """

    try:
        df = pd.read_sql_query(query, connection)
    finally:
        connection.close()

    return df


# Load months with available mortgage rates
@st.cache_data
def load_mortgage_rates():

    connection = get_connection()

    query = """
        SELECT
            sale_year,
            sale_month,
            AVG(mortgage_rate) AS mortgage_rate
        FROM ml_feature_table
        GROUP BY sale_year, sale_month
        ORDER BY sale_year, sale_month;
    """

    try:
        df = pd.read_sql_query(query, connection)
    finally:
        connection.close()

    return df


neighborhoods = load_neighborhoods()
mortgage_rates = load_mortgage_rates()


# Property inputs
st.subheader("Property Characteristics")

col1, col2 = st.columns(2)

with col1:
    overall_qual = st.slider(
        "Overall Quality",
        min_value=1,
        max_value=10,
        value=5
    )

    gr_liv_area = st.number_input(
        "Above-Ground Living Area (sq ft)",
        min_value=300,
        max_value=6000,
        value=1500,
        step=50
    )

    bedroom_abvgr = st.number_input(
        "Bedrooms",
        min_value=0,
        max_value=10,
        value=3
    )

with col2:
    full_bath = st.number_input(
        "Full Bathrooms",
        min_value=0,
        max_value=5,
        value=2
    )

    year_built = st.number_input(
        "Year Built",
        min_value=1870,
        max_value=2010,
        value=2000
    )

    garage_cars = st.selectbox(
        "Garage Capacity",
        options=[0, 1, 2, 3, 4]
    )


# Location and historical sale date
st.subheader("Location and Historical Sale Date")

col1, col2 = st.columns(2)

with col1:
    neighborhood = st.selectbox(
        "Neighborhood",
        options=neighborhoods["neighborhood"].tolist()
    )

with col2:
    available_dates = mortgage_rates[
        mortgage_rates["sale_year"] >= year_built
    ]

    date_options = available_dates.apply(
        lambda row: (
            int(row["sale_year"]),
            int(row["sale_month"])
        ),
        axis=1
    ).tolist()

    if date_options:
        selected_date = st.selectbox(
            "Historical Sale Date",
            options=date_options,
            format_func=lambda date: (
                f"{date[0]} - "
                f"{pd.Timestamp(date[0], date[1], 1).strftime('%B')}"
            )
        )

        selected_year, selected_month = selected_date
    else:
        st.warning(
            "No available historical sale dates exist after "
            "the selected construction year."
        )
        selected_year = None
        selected_month = None


# --------------------------------------
# GENERATE HOME PRICE PREDICTION
# --------------------------------------

st.divider()

st.subheader("Estimate a Home Sale Price")

if st.button(
    "Calculate Estimated Home Price",
    disabled=selected_year is None,
    type="primary"
):

    # Retrieve the selected neighborhood's demographic values
    location_data = neighborhoods[
        neighborhoods["neighborhood"] == neighborhood
    ].iloc[0]

    # Retrieve the mortgage rate for the selected month
    rate_data = mortgage_rates[
        (mortgage_rates["sale_year"] == selected_year)
        & (mortgage_rates["sale_month"] == selected_month)
    ].iloc[0]

    # Calculate derived features
    house_age = selected_year - year_built
    sale_quarter = ((selected_month - 1) // 3) + 1

    # Start with all 25 neighborhood indicators set to zero
    input_data = {
        column: 0
        for column in feature_columns
        if column.startswith("neighborhood_")
    }

    # Set the selected neighborhood indicator to one
    neighborhood_column = f"neighborhood_{neighborhood.lower()}"
    input_data[neighborhood_column] = 1

    # Add the remaining model features
    input_data.update({
        "overall_qual": overall_qual,
        "gr_liv_area": gr_liv_area,
        "bedroom_abvgr": bedroom_abvgr,
        "full_bath": full_bath,
        "year_built": year_built,
        "garage_cars": garage_cars,
        "median_household_income": location_data[
            "median_household_income"
        ],
        "population": location_data["population"],
        "bachelors_degree_count": location_data[
            "bachelors_degree_count"
        ],
        "sale_year": selected_year,
        "sale_month": selected_month,
        "sale_quarter": sale_quarter,
        "mortgage_rate": rate_data["mortgage_rate"],
        "house_age_at_sale": house_age,
    })

    # Arrange all 39 features in the exact training order
    input_df = pd.DataFrame(
        [input_data],
        columns=feature_columns
    )

    # Generate prediction
    predicted_price = model.predict(input_df)[0]

    # Calculate the estimated range using test MAE
    lower_estimate = predicted_price - test_mae
    upper_estimate = predicted_price + test_mae

    st.success("Prediction generated successfully!")

    st.metric(
        "Estimated Home Sale Price",
        f"${predicted_price:,.0f}"
    )

    col1, col2 = st.columns(2)

    col1.metric(
        "Lower Estimate",
        f"${lower_estimate:,.0f}"
    )

    col2.metric(
        "Upper Estimate",
        f"${upper_estimate:,.0f}"
    )

    st.caption(
        f"The estimate is shown with a range of approximately "
        f"${test_mae:,.0f} above and below the prediction, "
        f"based on the model's average absolute test error (MAE). "
        f"This is an illustrative range, not a statistical "
        f"prediction interval."
    )
