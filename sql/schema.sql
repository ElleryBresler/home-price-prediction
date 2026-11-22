-- One row per housing record in the Ames dataset.
CREATE TABLE IF NOT EXISTS dim_property (
    property_id INTEGER PRIMARY KEY,
    overall_qual INTEGER,
    gr_liv_area INTEGER,
    bedroom_abvgr INTEGER,
    full_bath INTEGER,
    year_built INTEGER,
    garage_cars NUMERIC(4,1)
);

-- One row per geographic area represented in the project.
CREATE TABLE IF NOT EXISTS dim_location (
    location_id INTEGER PRIMARY KEY,
    neighborhood TEXT NOT NULL UNIQUE,
    city TEXT NOT NULL DEFAULT 'Ames',
    county TEXT NOT NULL DEFAULT 'Story',
    state TEXT NOT NULL DEFAULT 'Iowa',
    median_household_income NUMERIC(12,2),
    population INTEGER,
    bachelors_degree_count INTEGER
);

-- One row per year and month represented in the project.
CREATE TABLE IF NOT EXISTS dim_date (
    date_id INTEGER PRIMARY KEY,
    sale_year INTEGER NOT NULL,
    sale_month INTEGER NOT NULL CHECK (sale_month BETWEEN 1 AND 12),
    sale_quarter INTEGER NOT NULL CHECK (sale_quarter BETWEEN 1 AND 4),
    UNIQUE (sale_year, sale_month)
);

-- One row per month of economic observations.
CREATE TABLE IF NOT EXISTS fact_economic_conditions (
    economic_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    date_id INTEGER NOT NULL REFERENCES dim_date(date_id),
    mortgage_rate NUMERIC(6,3),
    UNIQUE (date_id)
);

-- One row per home sale in the Ames dataset.
CREATE TABLE IF NOT EXISTS fact_home_sale (
    sale_id INTEGER PRIMARY KEY,
    property_id INTEGER NOT NULL REFERENCES dim_property(property_id),
    location_id INTEGER NOT NULL REFERENCES dim_location(location_id),
    date_id INTEGER NOT NULL REFERENCES dim_date(date_id),
    sale_price NUMERIC(12,2) NOT NULL CHECK (sale_price > 0)
);

-- Stores evaluation metrics for each model and dataset.
CREATE TABLE IF NOT EXISTS model_evaluation_metrics (
    evaluation_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    model_name TEXT NOT NULL,
    evaluation_date TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    dataset_name TEXT NOT NULL,
    mae NUMERIC(14,2) NOT NULL,
    rmse NUMERIC(14,2) NOT NULL,
    r_squared NUMERIC(8,5) NOT NULL
);

-- Stores one model prediction per home sale.
CREATE TABLE IF NOT EXISTS home_price_predictions (
    prediction_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    sale_id INTEGER NOT NULL REFERENCES fact_home_sale(sale_id),
    split TEXT NOT NULL CHECK (split IN ('train', 'validate', 'test')),
    actual NUMERIC(12,2) NOT NULL,
    predicted NUMERIC(12,2) NOT NULL,
    error NUMERIC(12,2) NOT NULL,
    model_name TEXT NOT NULL
);


-- One row per home sale, with joined, encoded features ready for modeling.
CREATE TABLE IF NOT EXISTS ml_feature_table (
    sale_id INTEGER PRIMARY KEY,
    overall_qual INTEGER,
    gr_liv_area INTEGER,
    bedroom_abvgr INTEGER,
    full_bath INTEGER,
    year_built INTEGER,
    house_age_at_sale INTEGER,
    garage_cars NUMERIC(4,1),
    median_household_income NUMERIC(12,2),
    population INTEGER,
    bachelors_degree_count INTEGER,
    sale_year INTEGER,
    sale_month INTEGER,
    sale_quarter INTEGER,
    mortgage_rate NUMERIC(6,3),
    sale_price NUMERIC(12,2) NOT NULL,
    split TEXT NOT NULL CHECK (split IN ('train', 'validate', 'test')),

    -- One-hot-encoded neighborhood features
    neighborhood_blmngtn INTEGER NOT NULL DEFAULT 0,
    neighborhood_blueste INTEGER NOT NULL DEFAULT 0,
    neighborhood_brdale INTEGER NOT NULL DEFAULT 0,
    neighborhood_brkside INTEGER NOT NULL DEFAULT 0,
    neighborhood_clearcr INTEGER NOT NULL DEFAULT 0,
    neighborhood_collgcr INTEGER NOT NULL DEFAULT 0,
    neighborhood_crawfor INTEGER NOT NULL DEFAULT 0,
    neighborhood_edwards INTEGER NOT NULL DEFAULT 0,
    neighborhood_gilbert INTEGER NOT NULL DEFAULT 0,
    neighborhood_idotrr INTEGER NOT NULL DEFAULT 0,
    neighborhood_meadowv INTEGER NOT NULL DEFAULT 0,
    neighborhood_mitchel INTEGER NOT NULL DEFAULT 0,
    neighborhood_names INTEGER NOT NULL DEFAULT 0,
    neighborhood_noridge INTEGER NOT NULL DEFAULT 0,
    neighborhood_npkvill INTEGER NOT NULL DEFAULT 0,
    neighborhood_nridght INTEGER NOT NULL DEFAULT 0,
    neighborhood_nwames INTEGER NOT NULL DEFAULT 0,
    neighborhood_oldtown INTEGER NOT NULL DEFAULT 0,
    neighborhood_sawyer INTEGER NOT NULL DEFAULT 0,
    neighborhood_sawyerw INTEGER NOT NULL DEFAULT 0,
    neighborhood_somerst INTEGER NOT NULL DEFAULT 0,
    neighborhood_stonebr INTEGER NOT NULL DEFAULT 0,
    neighborhood_swisu INTEGER NOT NULL DEFAULT 0,
    neighborhood_timber INTEGER NOT NULL DEFAULT 0,
    neighborhood_veenker INTEGER NOT NULL DEFAULT 0
);


-- Stores AI-generated explanations for test predictions.
CREATE TABLE IF NOT EXISTS ai_summaries (
    sale_id INTEGER PRIMARY KEY
        REFERENCES fact_home_sale(sale_id),
    summary TEXT NOT NULL,
    generated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    model_name TEXT NOT NULL
);