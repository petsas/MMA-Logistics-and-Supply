import sqlite3
import pandas as pd
from cldatawrangler import cldatawrangler
from clregressor import clregressor
from datetime import datetime

def create_procurement_table(db_path: str):
    """Create table for monthly procurement requests"""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS procurement_requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            drug_name TEXT NOT NULL,
            year INTEGER NOT NULL,
            month INTEGER NOT NULL,
            forecasted_consumption_units REAL NOT NULL,
            forecasted_consumption_thousands REAL NOT NULL,
            safety_stock_percent REAL NOT NULL,
            requested_quantity_units REAL NOT NULL,
            requested_quantity_thousands REAL NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(drug_name, year, month)
        )
    ''')
    
    # Create indexes
    cursor.execute('''
        CREATE INDEX IF NOT EXISTS idx_proc_drug ON procurement_requests(drug_name)
    ''')
    cursor.execute('''
        CREATE INDEX IF NOT EXISTS idx_proc_date ON procurement_requests(year, month)
    ''')
    cursor.execute('''
        CREATE INDEX IF NOT EXISTS idx_proc_drug_date ON procurement_requests(drug_name, year, month)
    ''')
    
    conn.commit()
    conn.close()

def generate_procurement_requests(db_path: str, csv_path: str, target_year: int, target_month: int, 
                                 safety_stock_percent: float, drug_name: str = None):
    """
    Generate procurement requests for a specific drug or all drugs for a specific future month.
    
    Args:
        db_path: Path to SQLite database
        csv_path: Path to CSV with historical data
        target_year: Target year for procurement
        target_month: Target month for procurement
        safety_stock_percent: Safety stock percentage (e.g., 20 for 20%)
        drug_name: Optional specific drug name. If None, processes all drugs.
    """
    # Load historical data
    dw = cldatawrangler(csv_path)
    
    if drug_name:
        # Process single drug
        drugs = [drug_name]
    else:
        # Process all drugs
        drugs = dw.get_available_drugs()
    
    # Get date range for historical data (use data up to current date or latest available)
    date_range = dw.get_date_range()
    max_historical_year = int(date_range['max_date'][:4])
    max_historical_month = int(date_range['max_date'][5:7])
    
    print(f"Generating procurement requests for {target_year}-{target_month:02d}")
    print(f"Safety stock: {safety_stock_percent}%")
    print(f"Historical data available up to: {date_range['max_date']}")
    print(f"Processing {len(drugs)} drugs...\n")
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    total_processed = 0
    failed_drugs = []
    
    for drug in drugs:
        try:
            # Get historical data up to the latest available
            timeseries = dw.get_drug_timeseries(drug, max_historical_year, max_historical_month)
            
            # Create regressor and calculate trend/seasonality
            regressor = clregressor(timeseries)
            analysis = regressor.calculate_trend_seasonality()
            
            # Forecast for target month
            forecast = regressor.forecast(target_year, target_month)
            
            if forecast.empty:
                print(f"  Warning: No forecast generated for {drug}")
                failed_drugs.append(drug)
                continue
            
            # Get forecasted consumption for the target month
            forecast_row = forecast[(forecast['year'] == target_year) & (forecast['month'] == target_month)]
            
            if forecast_row.empty:
                print(f"  Warning: No forecast for {target_year}-{target_month:02d} for {drug}")
                failed_drugs.append(drug)
                continue
            
            forecasted_consumption = forecast_row['forecast_quantity_units'].values[0]
            forecasted_consumption_thousands = forecast_row['forecast_quantity_thousands'].values[0]
            
            # Calculate requested quantity with safety stock
            safety_multiplier = 1 + (safety_stock_percent / 100)
            requested_quantity = forecasted_consumption * safety_multiplier
            requested_quantity_thousands = requested_quantity / 1000
            
            # Insert into database
            cursor.execute('''
                INSERT OR REPLACE INTO procurement_requests 
                (drug_name, year, month, forecasted_consumption_units, forecasted_consumption_thousands,
                 safety_stock_percent, requested_quantity_units, requested_quantity_thousands)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (drug, target_year, target_month, forecasted_consumption, forecasted_consumption_thousands,
                  safety_stock_percent, requested_quantity, requested_quantity_thousands))
            
            total_processed += 1
            print(f"  ✓ {drug}: {requested_quantity:,.0f} units (forecast: {forecasted_consumption:,.0f})")
            
        except Exception as e:
            print(f"  ✗ {drug}: Error - {e}")
            failed_drugs.append(drug)
    
    conn.commit()
    conn.close()
    
    print(f"\nCompleted: {total_processed}/{len(drugs)} drugs processed")
    if failed_drugs:
        print(f"Failed drugs: {len(failed_drugs)}")
        for drug in failed_drugs:
            print(f"  - {drug}")

def display_procurement_summary(db_path: str, year: int, month: int):
    """Display summary of procurement requests"""
    conn = sqlite3.connect(db_path)
    
    query = '''
        SELECT * FROM procurement_requests 
        WHERE year = ? AND month = ?
        ORDER BY requested_quantity_units DESC
    '''
    
    df = pd.read_sql_query(query, conn, params=(year, month))
    conn.close()
    
    if df.empty:
        print(f"No procurement requests found for {year}-{month:02d}")
        return
    
    print(f"\n{'='*80}")
    print(f"PROCUREMENT REQUESTS SUMMARY - {year}-{month:02d}")
    print(f"{'='*80}")
    print(f"Total drugs: {len(df)}")
    print(f"Total requested quantity: {df['requested_quantity_units'].sum():,.0f} units")
    print(f"Total forecasted consumption: {df['forecasted_consumption_units'].sum():,.0f} units")
    print(f"Safety stock applied: {df['safety_stock_percent'].iloc[0]}%")
    print(f"\nTop 10 drugs by requested quantity:")
    print(f"{'-'*80}")
    
    for _, row in df.head(10).iterrows():
        print(f"{row['drug_name']:40s} {row['requested_quantity_units']:>15,.0f} units (forecast: {row['forecasted_consumption_units']:>12,.0f})")

def main():
    db_path = '/Users/mattia/Desktop/SIIAM/daily_drug_usage.db'
    csv_path = '/Users/mattia/Desktop/SIIAM/synthetic_monthly_data.csv'
    
    # Create table
    print("Creating procurement requests table...")
    create_procurement_table(db_path)
    print("Table created successfully\n")
    
    # Example: Generate requests for a single drug (Pembrolizumab) for January 2028 with 5% safety stock
    target_year = 2028
    target_month = 1
    safety_stock_percent = 5
    drug_name = "Pembrolizumab"  # Set to None to process all drugs
    
    generate_procurement_requests(db_path, csv_path, target_year, target_month, safety_stock_percent, drug_name)
    
    # Display summary
    display_procurement_summary(db_path, target_year, target_month)
    
    print(f"\nDatabase updated at: {db_path}")

if __name__ == '__main__':
    main()
