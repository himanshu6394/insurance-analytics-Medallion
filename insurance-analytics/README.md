# Insurance Analytics Platform

Enterprise-grade data engineering pipeline and business intelligence dashboard for insurance analytics.

## Architecture

```
Raw Data (JSON)  →  Bronze Layer (Parquet)  →  Analytics Dashboard (Streamlit)
```

| Layer               | Purpose                                   | Technology        |
| ------------------- | ----------------------------------------- | ----------------- |
| **Data Generation** | Synthetic Indian insurance datasets       | Python, Random    |
| **Bronze Layer**    | Ingestion, validation, Parquet conversion | Pandas            |
| **Dashboard**       | Interactive BI with KPIs and charts       | Streamlit, Plotly |

## Project Structure

```
insurance-analytics/
├── indian_dashboard.py          # Main Streamlit dashboard
├── requirements.txt             # Python dependencies
├── config/
│   └── config.yaml              # Pipeline configuration
├── scripts/
│   └── generate_indian_data.py  # Data generator (Indian context)
├── pipelines/
│   └── pandas_bronze_layer.py   # Bronze layer pipeline
├── utils/
│   └── logger.py                # Logging utilities
└── data/
    ├── raw/                     # Source JSON files
    └── bronze/                  # Processed Parquet files
```

## Quick Start

```bash
# 1. Create and activate virtual environment
python -m venv insurance_env
insurance_env\Scripts\activate        # Windows
source insurance_env/bin/activate     # Linux / macOS

# 2. Install dependencies
pip install -r requirements.txt

# 3. Generate sample data
python scripts/generate_indian_data.py

# 4. Process through pipeline
python pipelines/pandas_bronze_layer.py

# 5. Launch dashboard
streamlit run indian_dashboard.py
```

Or simply launch the dashboard and use the **Generate New Data** button in the sidebar — the UI handles everything.

## Features

- **Regional context** — Indian states, cities, occupations, and payment methods (UPI, NEFT, etc.)
- **Indian currency formatting** — Lakhs and Crores with ₹ symbol
- **One-click pipeline** — Generate data and run pipeline from the dashboard
- **Upload support** — Analyse your own CSV / JSON / Excel files
- **Six dashboard views** — Overview, Data Summary, Customers, Claims, Financial, Upload
- **Professional UI** — Enterprise design with dark sidebar, metric cards, interactive Plotly charts

## Tech Stack

| Tool           | Role            |
| -------------- | --------------- |
| Python 3.11    | Core language   |
| Pandas         | Data processing |
| Streamlit      | Dashboard       |
| Plotly         | Visualisation   |
| Apache Parquet | Storage format  |
| PyYAML         | Configuration   |
