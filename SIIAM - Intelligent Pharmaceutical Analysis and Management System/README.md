# SIIAM - Intelligent Pharmaceutical Analysis and Management System

SIIAM (Sistema Intelligente di Analisi e Gestione Farmaceutica) is a comprehensive system for analyzing and managing daily drug usage, with features for sales forecasting, inventory management, and procurement report generation.

## Overview

SIIAM provides an integrated solution combining:
- SQLite database with historical data and forecasts
- Interactive Streamlit web interface
- Trend and seasonality-based forecasting algorithms
- Safety stock-based inventory management
- Automatic PDF procurement report generation

## Key Features

### 1. Daily Monitoring
- Interactive drug selection and date range filtering
- Daily consumption data visualization in tables and charts
- Summary statistics (total, average, maximum)

### 2. Trend and Seasonality Analysis
- Daily consumption charts
- 7-day moving average
- Weekly aggregation
- Automatic trend detection

### 3. Inventory Management
- Daily availability monitoring
- Availability vs consumption comparison
- Automatic residual availability calculation
- Low stock alerts

### 4. Scenario Simulation
- Configurable safety stock range (min-max %)
- Real-time availability simulation
- Scenario vs current situation comparison
- Logarithmic scale charts for better visualization

### 5. Procurement Reports
- Future demand forecasting
- Safety stock-based request calculation
- Detailed reports for all drugs
- Professional PDF download

### 6. Interactive Dashboard
- Modern and responsive interface
- Interactive charts
- Dynamic filters
- Access from any device

## Technology Stack

- **Language:** Python 3.9+
- **Database:** SQLite
- **Web Interface:** Streamlit
- **Data Analysis:** Pandas, NumPy
- **Visualization:** Plotly
- **PDF Generation:** ReportLab

## Project Structure

```
SIIAM/
├── daily_drug_usage.db              # SQLite database
├── synthetic_monthly_data.csv        # Monthly synthetic data
├── principi_attivi_sistemi.csv      # Active ingredients data
├── streamlit_daily_app.py           # Main Streamlit application
├── cldatawrangler.py                # Data loading and filtering
├── clregressor.py                   # Trend and seasonality analysis
├── generate_procurement.py          # Procurement report generation
├── create_daily_db.py               # Database creation script
├── create_availability_table.py     # Availability table creation
├── create_daily_availability.py     # Daily availability calculation
└── fix_availability_data.py         # Availability data correction
```

## Getting Started

### Prerequisites
- Python 3.9 or higher
- Required packages (install via pip):
  - streamlit
  - pandas
  - plotly
  - reportlab
  - sqlite3

### Installation
1. Clone or download the project
2. Install dependencies:
   ```bash
   pip install streamlit pandas plotly reportlab
   ```
3. Run the application:
   ```bash
   streamlit run streamlit_daily_app.py
   ```
4. Open the browser at `http://localhost:8501`

## Usage

1. **Select a drug** from the dropdown in the sidebar
2. **Choose a date range** for analysis
3. **Click "Query Data"** to load daily consumption data
4. **View charts and tables** showing consumption patterns
5. **Analyze availability** by setting safety stock parameters
6. **Generate procurement reports** by selecting year/month and safety stock percentage
7. **Download PDF reports** for documentation

## Database Schema

### daily_drug_usage
- drug_name, date, quantity_units, quantity_thousands

### monthly_availability
- drug_name, year, month, availability_units, consumption_units, safety_stock_ratio

### daily_availability
- drug_name, date, daily_availability_units, cumulative_consumption_units

### procurement_requests
- drug_name, year, month, forecasted_consumption_units, safety_stock_percent, requested_quantity_units

## Target Users

- Pharmacists
- Warehouse managers
- Hospital administrators
- Procurement officers

## License

This project is for demonstration and educational purposes.

## Contact

For questions or support, please refer to the project documentation.


## Contributors

Mattia Gallo
Michele Picariello
Alessandro Pignatelli
