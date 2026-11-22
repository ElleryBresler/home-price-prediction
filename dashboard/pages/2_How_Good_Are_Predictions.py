
import streamlit as st
import pandas as pd
import plotly.express as px
from database import get_connection


# --------------------------------------
# PAGE CONFIGURATION
# --------------------------------------

st.set_page_config(
    page_title="Prediction Performance",
    page_icon="🏠",
    layout="wide"
)


# --------------------------------------
# PAGE TITLE
# --------------------------------------

st.title("How Good Are the Predictions?")

st.write(
    "An evaluation of how accurately the Gradient Boosting model "
    "predicted home sale prices for properties it had not seen "
    "during training."
)


# --------------------------------------
# LOAD PREDICTIONS FROM POSTGRESQL
# --------------------------------------

@st.cache_data
def load_predictions():

    connection = get_connection()

    query = """
        SELECT
            sale_id,
            split,
            actual,
            predicted,
            error,
            model_name
        FROM home_price_predictions
        WHERE LOWER(split) IN ('validate', 'validation', 'test')
        ORDER BY split, sale_id;
    """

    try:
        df = pd.read_sql_query(query, connection)
    finally:
        connection.close()

    return df

# --------------------------------------
# LOAD AI SUMMARIES FROM POSTGRESQL
# --------------------------------------

@st.cache_data
def load_ai_summaries():

    connection = get_connection()

    query = """
        SELECT
            sale_id,
            summary,
            generated_at
        FROM ai_summaries
        ORDER BY sale_id;
    """

    try:
        df = pd.read_sql_query(query, connection)
    finally:
        connection.close()

    return df
predictions = load_predictions()


# --------------------------------------
# DISPLAY DATA FOR INITIAL TESTING
# --------------------------------------

test_predictions = predictions[
    predictions["split"].str.lower() == "test"
].copy()

st.subheader("Predicted vs. Actual Home Sale Prices")

st.write(
    "Each point represents a home in the test dataset. "
    "The closer a point is to the diagonal line, the more accurate the prediction."
)

fig = px.scatter(
    test_predictions,
    x="actual",
    y="predicted",
    hover_data=["sale_id", "error"],
    labels={
        "actual": "Actual Sale Price ($)",
        "predicted": "Predicted Sale Price ($)",
    },
    title="Actual vs. Predicted Sale Prices",
)

# Add a diagonal reference line representing perfect predictions
minimum = min(
    test_predictions["actual"].min(),
    test_predictions["predicted"].min()
)

maximum = max(
    test_predictions["actual"].max(),
    test_predictions["predicted"].max()
)

fig.add_shape(
    type="line",
    x0=minimum,
    y0=minimum,
    x1=maximum,
    y1=maximum,
    line=dict(color="red", dash="dash"),
)

fig.update_layout(
    xaxis_tickprefix="$",
    xaxis_tickformat=",",
    yaxis_tickprefix="$",
    yaxis_tickformat=",",
)

st.plotly_chart(fig, use_container_width=True)


st.subheader("Model Performance vs. Baseline")

baseline_mae = 59407.42
model_mae = 20683.22

improvement = (1 - model_mae / baseline_mae) * 100

col1, col2, col3 = st.columns(3)

col1.metric(
    "Baseline MAE",
    f"${baseline_mae:,.0f}"
)

col2.metric(
    "Gradient Boosting MAE",
    f"${model_mae:,.0f}"
)

col3.metric(
    "Improvement",
    f"{improvement:.1f}%"
)

st.write(
    "The Gradient Boosting model reduced the average prediction error "
    "by approximately 65% compared with the baseline model on the "
    "validation dataset."
)

st.subheader("Biggest Prediction Errors")

st.write(
    "The following properties had the largest differences between "
    "their actual sale prices and the model's predictions."
)

test_mae = 22079.09

biggest_misses = test_predictions.copy()

biggest_misses["absolute_error"] = (
    biggest_misses["actual"] - biggest_misses["predicted"]
).abs()

biggest_misses["times_test_mae"] = (
    biggest_misses["absolute_error"] / test_mae
)

biggest_misses = biggest_misses.sort_values(
    "absolute_error",
    ascending=False
).head(10)

biggest_misses = biggest_misses[
    [
        "sale_id",
        "actual",
        "predicted",
        "absolute_error",
        "times_test_mae",
    ]
]

biggest_misses = biggest_misses.rename(
    columns={
        "sale_id": "Sale ID",
        "actual": "Actual Price",
        "predicted": "Predicted Price",
        "absolute_error": "Absolute Error",
        "times_test_mae": "Error Compared to Average",
    }
)

st.dataframe(
    biggest_misses.style.format({
        "Actual Price": "${:,.0f}",
        "Predicted Price": "${:,.0f}",
        "Absolute Error": "${:,.0f}",
        "Error Compared to Average": "{:.1f}x",
    }),
    use_container_width=True,
    hide_index=True,
)

st.subheader("Most Unusual Prediction")

st.write(
    "Sale ID 899 had the largest prediction error in the test dataset. "
    "The home sold for $611,657, while the model predicted $371,346, "
    "underestimating the sale price by $240,311 (10.9 times the model's "
    "average test error). This illustrates that the model can struggle "
    "to accurately value properties at the higher end of the market."
)

# --------------------------------------
# AI-GENERATED PREDICTION EXPLANATIONS
# --------------------------------------

st.subheader("AI Explanations of the Largest Prediction Errors")

st.write(
    "AI-generated explanations use each property's characteristics, "
    "actual sale price, and predicted sale price to help interpret "
    "the model's largest prediction errors. These summaries are "
    "generated in advance and stored in PostgreSQL."
)

ai_summaries = load_ai_summaries()

# Get the five largest prediction misses
top_five_ids = biggest_misses.head(5)["Sale ID"].tolist()

# Match those properties to their AI summaries
top_summaries = ai_summaries[
    ai_summaries["sale_id"].isin(top_five_ids)
]

# Display summaries in order of largest prediction error
for _, miss in biggest_misses.head(5).iterrows():

    sale_id = int(miss["Sale ID"])

    summary = top_summaries[
        top_summaries["sale_id"] == sale_id
    ]

    if not summary.empty:

        st.markdown(f"**Sale ID {sale_id}**")

        st.write(summary.iloc[0]["summary"])

        st.caption(
            f"Prediction error: ${miss['Absolute Error']:,.0f}"
        )

        st.divider()

    else:
        st.warning(f"No AI summary found for Sale ID {sale_id}.")