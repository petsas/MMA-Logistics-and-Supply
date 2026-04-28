import sqlite3
import pandas as pd
from datetime import datetime

def create_daily_availability_table(db_path: str):
    """Create table for daily availability (cumulative)"""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS daily_availability (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            drug_name TEXT NOT NULL,
            date DATE NOT NULL,
            monthly_availability_units REAL NOT NULL,
            cumulative_consumption_units REAL NOT NULL,
            daily_availability_units REAL NOT NULL,
            daily_availability_thousands REAL NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(drug_name, date)
        )
    ''')
    
    # Create indexes
    cursor.execute('''
        CREATE INDEX IF NOT EXISTS idx_daily_avail_drug ON daily_availability(drug_name)
    ''')
    cursor.execute('''
        CREATE INDEX IF NOT EXISTS idx_daily_avail_date ON daily_availability(date)
    ''')
    cursor.execute('''
        CREATE INDEX IF NOT EXISTS idx_daily_avail_drug_date ON daily_availability(drug_name, date)
    ''')
    
    conn.commit()
    conn.close()

def calculate_daily_availability(db_path: str):
    """Calculate daily availability for all drugs"""
    conn = sqlite3.connect(db_path)
    
    # Get all unique drug names and dates
    drugs_df = pd.read_sql_query('SELECT DISTINCT drug_name FROM daily_drug_usage ORDER BY drug_name', conn)
    dates_df = pd.read_sql_query('SELECT DISTINCT date FROM daily_drug_usage ORDER BY date', conn)
    
    # Get monthly availability
    monthly_avail_df = pd.read_sql_query('SELECT * FROM monthly_availability', conn)
    
    # Get daily consumption
    daily_consumption_df = pd.read_sql_query('SELECT * FROM daily_drug_usage', conn)
    daily_consumption_df['date'] = pd.to_datetime(daily_consumption_df['date'])
    
    total_records = 0
    batch_data = []
    
    print("Calculating daily availability...")
    
    for drug in drugs_df['drug_name']:
        print(f"  Processing: {drug}")
        
        # Get monthly availability for this drug
        drug_monthly = monthly_avail_df[monthly_avail_df['drug_name'] == drug].copy()
        
        # Get daily consumption for this drug
        drug_daily = daily_consumption_df[daily_consumption_df['drug_name'] == drug].copy()
        drug_daily = drug_daily.sort_values('date')
        
        for _, daily_row in drug_daily.iterrows():
            date = daily_row['date']
            year = date.year
            month = date.month
            
            # Get monthly availability for this month
            monthly_row = drug_monthly[(drug_monthly['year'] == year) & (drug_monthly['month'] == month)]
            
            if monthly_row.empty:
                continue
            
            monthly_avail = monthly_row['availability_units'].values[0]
            
            # Calculate cumulative consumption up to this date in the month
            month_start = date.replace(day=1)
            consumption_in_month = drug_daily[
                (drug_daily['date'] >= month_start) & 
                (drug_daily['date'] <= date)
            ]['quantity_units'].sum()
            
            # Daily availability = monthly availability - cumulative consumption
            daily_avail = monthly_avail - consumption_in_month
            
            # Ensure non-negative
            daily_avail = max(0, daily_avail)
            
            batch_data.append((
                drug,
                date.date(),
                monthly_avail,
                consumption_in_month,
                daily_avail,
                daily_avail / 1000
            ))
            
            total_records += 1
            
            # Insert in batches
            if len(batch_data) >= 1000:
                cursor = conn.cursor()
                cursor.executemany(
                    '''INSERT OR REPLACE INTO daily_availability 
                       (drug_name, date, monthly_availability_units, cumulative_consumption_units,
                        daily_availability_units, daily_availability_thousands)
                       VALUES (?, ?, ?, ?, ?, ?)''',
                    batch_data
                )
                conn.commit()
                batch_data = []
    
    # Insert remaining records
    if batch_data:
        cursor = conn.cursor()
        cursor.executemany(
            '''INSERT OR REPLACE INTO daily_availability 
               (drug_name, date, monthly_availability_units, cumulative_consumption_units,
                daily_availability_units, daily_availability_thousands)
               VALUES (?, ?, ?, ?, ?, ?)''',
            batch_data
        )
        conn.commit()
    
    print(f"Generated {total_records} daily availability records")
    conn.close()

def display_statistics(db_path: str):
    """Display statistics about daily availability"""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Total records
    cursor.execute('SELECT COUNT(*) FROM daily_availability')
    total_records = cursor.fetchone()[0]
    
    # Total drugs
    cursor.execute('SELECT COUNT(DISTINCT drug_name) FROM daily_availability')
    total_drugs = cursor.fetchone()[0]
    
    # Date range
    cursor.execute('SELECT MIN(date), MAX(date) FROM daily_availability')
    date_range = cursor.fetchone()
    
    # Average daily availability
    cursor.execute('SELECT AVG(daily_availability_units) FROM daily_availability')
    avg_avail = cursor.fetchone()[0]
    
    # Check for negative values
    cursor.execute('SELECT COUNT(*) FROM daily_availability WHERE daily_availability_units < 0')
    negatives = cursor.fetchone()[0]
    
    conn.close()
    
    print("\nDatabase Statistics:")
    print(f"  Total records: {total_records}")
    print(f"  Total drugs: {total_drugs}")
    print(f"  Date range: {date_range[0]} to {date_range[1]}")
    print(f"  Average daily availability: {avg_avail:,.0f} units")
    print(f"  Negative values: {negatives}")

def main():
    db_path = '/Users/mattia/Desktop/SIIAM/daily_drug_usage.db'
    
    print("Creating daily availability table...")
    create_daily_availability_table(db_path)
    print("Table created successfully\n")
    
    print("Calculating daily availability...")
    calculate_daily_availability(db_path)
    
    display_statistics(db_path)
    
    print(f"\nDatabase updated at: {db_path}")

if __name__ == '__main__':
    main()
