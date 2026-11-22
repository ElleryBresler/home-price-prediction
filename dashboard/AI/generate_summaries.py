# --------------------------------------
# File: ai/generate_summaries.py
# Purpose: Generate AI summaries for test predictions
# --------------------------------------

import os
from pathlib import Path

import psycopg2
from dotenv import load_dotenv
from openai import OpenAI


PROJECT_DIR = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_DIR / ".env")


def get_connection():
    """Connect to the PostgreSQL database."""

    return psycopg2.connect(
        host=os.getenv("DB_HOST") or os.getenv("PGHOST", "localhost"),
        port=os.getenv("DB_PORT") or os.getenv("PGPORT", "5432"),
        dbname=os.getenv("DB_NAME") or os.getenv(
            "PGDATABASE", "home_price_prediction"
        ),
        user=os.getenv("DB_USER") or os.getenv("PGUSER", "postgres"),
        password=os.getenv("DB_PASSWORD") or os.getenv("PGPASSWORD"),
    )


def load_test_predictions(connection):
    """Retrieve test predictions that do not already have AI summaries."""

    query = """
        SELECT
            p.sale_id,
            p.actual,
            p.predicted,
            p.error,
            f.overall_qual,
            f.gr_liv_area,
            f.bedroom_abvgr,
            f.full_bath,
            f.garage_cars,
            f.year_built,
            f.house_age_at_sale
        FROM home_price_predictions AS p
        JOIN ml_feature_table AS f
            ON p.sale_id = f.sale_id
        LEFT JOIN ai_summaries AS a
            ON p.sale_id = a.sale_id
        WHERE p.split = 'test'
          AND p.model_name = 'Gradient Boosting'
          AND a.sale_id IS NULL
        ORDER BY p.sale_id;
    """

    with connection.cursor() as cursor:
        cursor.execute(query)
        return cursor.fetchall()



def generate_summary(client, row):
    """Generate a plain-language explanation for one prediction."""

    (
        sale_id,
        actual,
        predicted,
        error,
        overall_qual,
        living_area,
        bedrooms,
        bathrooms,
        garage_cars,
        year_built,
        house_age,
    ) = row

    prompt = f"""
    You are helping a real estate professional understand a home price
    prediction made by a machine learning model.

    Explain the following prediction in 2-3 concise sentences.

    Property ID: {sale_id}
    Overall quality rating: {overall_qual} out of 10
    Above-ground living area: {living_area} square feet
    Bedrooms: {bedrooms}
    Full bathrooms: {bathrooms}
    Garage capacity: {garage_cars} cars
    Year built: {year_built}
    Age at time of sale: {house_age} years

    Actual sale price: ${actual:,.2f}
    Predicted sale price: ${predicted:,.2f}
    Prediction error: ${abs(error):,.2f}

    Explain whether the model overestimated or underestimated the sale
    price and briefly describe the prediction error.

    Only use the facts provided. Do not invent property characteristics,
    causes, or explanations that are not supported by the data.
    """

    response = client.responses.create(
        model="gpt-5-mini",
        input=prompt,
    )

    return response.output_text.strip()


def save_summary(connection, sale_id, summary):
    """Save or update a summary in PostgreSQL."""

    query = """
        INSERT INTO ai_summaries (
            sale_id,
            summary,
            generated_at,
            model_name
        )
        VALUES (%s, %s, CURRENT_TIMESTAMP, %s)
        ON CONFLICT (sale_id)
        DO UPDATE SET
            summary = EXCLUDED.summary,
            generated_at = CURRENT_TIMESTAMP,
            model_name = EXCLUDED.model_name;
    """

    with connection.cursor() as cursor:
        cursor.execute(
            query,
            (sale_id, summary, "gpt-5-mini"),
        )


def main():

    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        raise ValueError(
            "OPENAI_API_KEY was not found. Check your .env file."
        )

    client = OpenAI(api_key=api_key)
    connection = get_connection()

    try:
        predictions = load_test_predictions(connection)

        print(f"Found {len(predictions)} test predictions.")

        for index, row in enumerate(predictions, start=1):

            sale_id = row[0]

            print(
                f"Generating summary {index} of "
                f"{len(predictions)} for Sale ID {sale_id}..."
            )

            summary = generate_summary(client, row)

            save_summary(connection, sale_id, summary)

            # Commit each successful summary.
            connection.commit()

        print("\nAI summaries generated successfully.")

    finally:
        connection.close()


if __name__ == "__main__":
    main()