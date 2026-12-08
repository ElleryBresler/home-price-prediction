# Home Price Prediction

An applied analytics project that combines a reproducible data pipeline, a PostgreSQL star schema, machine-learning models, and a Streamlit dashboard to explore and predict residential sale prices.

## Business question

**How accurately can historical housing, neighborhood, and mortgage-rate data predict the sale price of a home in Ames, Iowa, and how can those predictions help real estate professionals and homeowners make more informed pricing decisions?**

The intended user is a real estate professional or homeowner evaluating a property's potential sale price. The dashboard helps users explore historical sales patterns, understand model performance, and generate an estimate for a property with selected characteristics.

> **Important limitation:** The model is trained on Ames, Iowa home sales from 2006–2010. It is an educational demonstration using historical data, not a current appraisal or a reliable estimate of today's market value.

## Data sources

- **Ames Housing:** The House Prices: Advanced Regression Techniques competition dataset from [Kaggle](https://www.kaggle.com/competitions/house-prices-advanced-regression-techniques/data). The `train.csv` file supplies property characteristics and historical sale prices. You must download it yourself; it is not included in this repository.
- **U.S. Census Bureau API:** Neighborhood-level demographic and socioeconomic information used to enrich the housing data.
- **Federal Reserve Economic Data (FRED):** The 30-year fixed-rate mortgage series (`MORTGAGE30US`), retrieved through the FRED API.

See [docs/field_sources.md](docs/field_sources.md) for field-level source details and [docs/missing_data.md](docs/missing_data.md) for missing-data decisions.

## Project workflow

1. Extract the Ames Housing file, Census data, and historical mortgage-rate data.
2. Clean and transform source data into dimension and fact tables.
3. Load the tables into PostgreSQL using the project's star schema.
4. Run data-quality checks and build the machine-learning feature table.
5. Prepare chronological training, validation, and test datasets.
6. Train and compare a baseline, Linear Regression, Random Forest, and Gradient Boosting model.
7. Evaluate the selected model on held-out test data and save predictions.
8. Generate AI-written summaries of prediction errors using the OpenAI API.
9. Explore the data, model results, and interactive price calculator in Streamlit.

The pipeline is orchestrated by `run_pipeline.py`. The database design is in [sql/schema.sql](sql/schema.sql), and the data-flow diagram is in [docs/data_flow.png](docs/data_flow.png).

## Prerequisites

Install the following before setting up the project:

- Git
- Python 3.11 or a compatible Python version
- PostgreSQL and a way to create a database (for example, pgAdmin)
- Access to the Kaggle Ames Housing competition dataset
- A [FRED API key](https://fred.stlouisfed.org/docs/api/api_key.html)
- An [OpenAI API key](https://platform.openai.com/api-keys) for the AI-summary pipeline step

## Setup on a new computer

### 1. Clone the repository

```bash
git clone https://github.com/ElleryBresler/home-price-prediction.git
cd home-price-prediction
```

### 2. Download the Ames Housing data

Download the data files for [House Prices: Advanced Regression Techniques](https://www.kaggle.com/competitions/house-prices-advanced-regression-techniques/data) from Kaggle. Extract the archive and place `train.csv` here:

```text
data/manual/train.csv
```

The `data/manual/` directory is intentionally excluded from Git because the competition data should be downloaded by each user. Check that the file is present and valid:

```bash
python etl/check_ames_data.py
```

### 3. Create and activate a virtual environment

From the repository root:

```bash
python -m venv .venv
```

Activate it using the command for your operating system.

**Windows PowerShell**
```powershell
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux**
```bash
source .venv/bin/activate
```

If PowerShell blocks activation, use the Python executable inside the environment directly or follow Microsoft's guidance for your local execution policy. Do not change system-wide security settings just for this project.

### 4. Install dependencies

With the virtual environment activated:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 5. Configure environment variables

Create your local `.env` file from the committed template.

**Windows PowerShell**
```powershell
Copy-Item .env.example .env
```

**macOS / Linux**
```bash
cp .env.example .env
```

Edit `.env` and enter your own PostgreSQL connection details and API keys:

- `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, and `DB_PASSWORD`: your local PostgreSQL connection settings.
- `FRED_API_KEY`: your FRED API key.
- `OPENAI_API_KEY`: your OpenAI API key, required for the final AI-summary step of the pipeline.

The database name should match the database you create in the next step (the default project name is `home_price_prediction`). Never commit or share your `.env` file. The committed `.env.example` contains variable names only, not credentials.

### 6. Create the PostgreSQL database and initialize its schema

Start PostgreSQL and create an empty database named `home_price_prediction` (or use the name you entered as `DB_NAME` in `.env`).

With the virtual environment active and `.env` configured, initialize the project tables:

```bash
python init_housing_schema.py
```

This runs `sql/schema.sql` against the configured database. It creates the tables if they do not already exist; it does not create the PostgreSQL database itself.

### 7. Run the complete pipeline

From the repository root, run:

```bash
python run_pipeline.py
```

The pipeline checks that the required database tables exist, then runs the extraction, transformation, loading, data-quality, feature-building, model-training/evaluation, and AI-summary steps. It stops and reports an error if a step fails. The first run requires working PostgreSQL credentials, the downloaded Kaggle file, a valid FRED key, and a valid OpenAI key.

The pipeline creates processed files under `data/clean/` and saves the trained model and prediction results used by the dashboard. Generated data and model artifacts are excluded from version control and are recreated by running the pipeline.

To verify the saved model results after a successful run:

```bash
python etl/verify_model_results.py
```

### 8. Launch the Streamlit dashboard

After the pipeline completes successfully:

```bash
streamlit run dashboard/app.py
```

Streamlit displays a local URL in the terminal and normally opens it in your browser. If it does not open automatically, copy that URL into your browser. To stop the dashboard, press `Ctrl+C` in the terminal.

## Dashboard pages

1. **What Happened?** Explore historical home sales, sale prices, property quality, and neighborhood comparisons.
2. **How Good Are the Predictions?** Review predicted versus actual prices, model performance, large prediction errors, and AI-generated explanations.
3. **What Should We Do?** Review pricing considerations and use the interactive calculator to estimate a historical sale price from property characteristics.

The calculator uses the Gradient Boosting model created by the pipeline. Its displayed range is based on the model's test-set mean absolute error (MAE); it is an illustrative range, not a statistical prediction interval.

## Repository structure

```text
home-price-prediction/
├── README.md
├── requirements.txt
├── .gitignore
├── .env.example
├── .env                    # local only; never commit
├── data/
│   ├── manual/              # Kaggle train.csv; download separately
│   ├── raw/                 # extracted source data
│   └── clean/               # transformed data and model datasets
├── docs/
│   ├── data_flow.png
│   ├── field_sources.md
│   ├── missing_data.md
│   ├── model_report.md
│   ├── dashboard_notes.md
│   └── figures/
├── etl/                    # extraction, transformation, loading, QA, features
├── model/                  # model training and saved model artifact
├── dashboard/
│   ├── app.py               # Streamlit entry point
│   ├── database.py          # PostgreSQL connection helper
│   ├── AI/                  # AI-generated prediction summaries
│   └── pages/               # additional Streamlit pages
├── sql/
│   ├── schema.sql
│   └── model_results.sql
├── init_housing_schema.py
├── db_check.py
└── run_pipeline.py
```

## Reproducibility and security notes

- `requirements.txt` lists the Python dependencies.
- `.env.example` documents the required environment variables; create your own untracked `.env`.
- `.gitignore` excludes the virtual environment, environment files, downloaded Kaggle data, generated data, and saved model artifacts.
- The Kaggle dataset, PostgreSQL database, and API credentials are not bundled with this repository. A new user must supply these prerequisites before the full pipeline and dashboard can run.
