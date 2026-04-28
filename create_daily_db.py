import sqlite3
import csv
import random
import numpy as np
from datetime import datetime, timedelta
from typing import List, Dict

def parse_number(value):
    """Parse number string like '134,3' or '11,4'"""
    if not value or value.strip() == '':
        return 0.0
    
    value = value.strip().replace(',', '.').replace('>', '')
    
    try:
        return float(value)
    except ValueError:
        return 0.0

def read_drug_names(csv_path: str) -> List[str]:
    """Read drug names from the CSV file"""
    drugs = []
    
    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        rows = list(reader)
    
    # Skip header row
    for row in rows[1:]:
        if len(row) < 2:
            continue
        
        drug_name = row[0].strip()
        
        # Skip the ATC category row
        if drug_name.startswith('L -') or not drug_name:
            continue
        
        drugs.append(drug_name)
    
    return drugs

def create_database(db_path: str):
    """Create SQLite database with appropriate schema"""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Create table for daily drug usage
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS daily_drug_usage (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            drug_name TEXT NOT NULL,
            date DATE NOT NULL,
            quantity_units REAL NOT NULL,
            quantity_thousands REAL NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create indexes for better query performance
    cursor.execute('''
        CREATE INDEX IF NOT EXISTS idx_drug_name ON daily_drug_usage(drug_name)
    ''')
    cursor.execute('''
        CREATE INDEX IF NOT EXISTS idx_date ON daily_drug_usage(date)
    ''')
    cursor.execute('''
        CREATE INDEX IF NOT EXISTS idx_drug_date ON daily_drug_usage(drug_name, date)
    ''')
    
    conn.commit()
    conn.close()

def generate_daily_quantity(baseline: float, day_of_year: int, day_of_week: int, 
                            drug_name: str) -> float:
    """
    Generate daily quantity with realistic patterns.
    
    Args:
        baseline: Base daily quantity (thousands)
        day_of_year: Day of year (1-365/366)
        day_of_week: Day of week (0=Monday, 6=Sunday)
        drug_name: Name of the drug
    
    Returns:
        Daily quantity in thousands
    """
    # Weekly pattern (lower on weekends)
    weekly_factor = 1.0
    if day_of_week >= 5:  # Saturday, Sunday
        weekly_factor = random.uniform(0.3, 0.6)
    elif day_of_week == 4:  # Friday
        weekly_factor = random.uniform(0.7, 0.9)
    
    # Seasonal pattern (slight variations throughout the year)
    seasonal_factor = 1.0 + 0.1 * np.sin(2 * np.pi * day_of_year / 365)
    
    # Add some drug-specific randomness
    drug_factor = random.uniform(0.8, 1.2)
    
    # Gaussian noise
    noise = np.random.normal(0, 0.5)
    
    # Calculate final quantity
    daily_quantity = baseline * weekly_factor * seasonal_factor * drug_factor + noise
    
    # Ensure positive values
    daily_quantity = max(0.01, daily_quantity)
    
    return daily_quantity

def generate_daily_data(db_path: str, drugs: List[str], start_date: datetime, 
                       end_date: datetime):
    """
    Generate and insert daily synthetic data for all drugs.
    
    Args:
        db_path: Path to SQLite database
        drugs: List of drug names
        start_date: Start date
        end_date: End date
    """
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    total_days = (end_date - start_date).days + 1
    total_records = len(drugs) * total_days
    
    print(f"Generating {total_records} daily records for {len(drugs)} drugs...")
    print(f"Date range: {start_date.date()} to {end_date.date()}")
    print(f"Total days: {total_days}")
    
    # Assign baseline daily quantities for each drug
    # Using the monthly baseline divided by 30 as daily baseline
    drug_baselines = {}
    for drug in drugs:
        # Random baseline between 0.05 and 0.5 thousands per day
        baseline = random.uniform(0.05, 0.5)
        drug_baselines[drug] = baseline
    
    current_date = start_date
    record_count = 0
    batch_size = 1000
    batch_data = []
    
    while current_date <= end_date:
        day_of_year = current_date.timetuple().tm_yday
        day_of_week = current_date.weekday()
        
        for drug in drugs:
            baseline = drug_baselines[drug]
            quantity_thousands = generate_daily_quantity(
                baseline, day_of_year, day_of_week, drug
            )
            quantity_units = quantity_thousands * 1000
            
            batch_data.append((
                drug,
                current_date.date(),
                quantity_units,
                quantity_thousands
            ))
            
            record_count += 1
            
            # Insert in batches
            if len(batch_data) >= batch_size:
                cursor.executemany(
                    '''INSERT INTO daily_drug_usage 
                       (drug_name, date, quantity_units, quantity_thousands) 
                       VALUES (?, ?, ?, ?)''',
                    batch_data
                )
                conn.commit()
                batch_data = []
                
                if record_count % 10000 == 0:
                    print(f"  Progress: {record_count}/{total_records} records inserted")
        
        current_date += timedelta(days=1)
    
    # Insert remaining records
    if batch_data:
        cursor.executemany(
            '''INSERT INTO daily_drug_usage 
               (drug_name, date, quantity_units, quantity_thousands) 
               VALUES (?, ?, ?, ?)''',
            batch_data
        )
        conn.commit()
    
    print(f"Completed: {record_count} records inserted")
    
    conn.close()

def main():
    # Configuration
    csv_path = '/Users/mattia/Desktop/SIIAM/principi_attivi_sistemi.csv'
    db_path = '/Users/mattia/Desktop/SIIAM/daily_drug_usage.db'
    
    # Date range: 01/01/2026 to 31/12/2027 (2 years)
    start_date = datetime(2026, 1, 1)
    end_date = datetime(2027, 12, 31)
    
    print("Reading drug names from CSV...")
    drugs = read_drug_names(csv_path)
    print(f"Found {len(drugs)} drugs\n")
    
    print("Creating SQLite database...")
    create_database(db_path)
    print("Database created successfully\n")
    
    print("Generating daily synthetic data...")
    generate_daily_data(db_path, drugs, start_date, end_date)
    
    print(f"\nDatabase created at: {db_path}")
    
    # Display some statistics
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    cursor.execute('SELECT COUNT(*) FROM daily_drug_usage')
    total_records = cursor.fetchone()[0]
    
    cursor.execute('SELECT COUNT(DISTINCT drug_name) FROM daily_drug_usage')
    total_drugs = cursor.fetchone()[0]
    
    cursor.execute('SELECT MIN(date), MAX(date) FROM daily_drug_usage')
    date_range = cursor.fetchone()
    
    cursor.execute('SELECT drug_name, SUM(quantity_units) as total FROM daily_drug_usage GROUP BY drug_name ORDER BY total DESC LIMIT 5')
    top_drugs = cursor.fetchall()
    
    conn.close()
    
    print("\nDatabase Statistics:")
    print(f"  Total records: {total_records}")
    print(f"  Total drugs: {total_drugs}")
    print(f"  Date range: {date_range[0]} to {date_range[1]}")
    print("\nTop 5 drugs by total usage:")
    for drug, total in top_drugs:
        print(f"  {drug}: {total:,.0f} units")

if __name__ == '__main__':
    main()
