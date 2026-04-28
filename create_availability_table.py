import sqlite3
import random
import numpy as np
from datetime import datetime, timedelta
from typing import List, Dict

def get_drug_list(db_path: str) -> List[str]:
    """Get list of drugs from database"""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute('SELECT DISTINCT drug_name FROM daily_drug_usage ORDER BY drug_name')
    drugs = [row[0] for row in cursor.fetchall()]
    conn.close()
    return drugs

def get_monthly_consumption(db_path: str, drug_name: str, year: int, month: int) -> float:
    """Get total consumption for a drug in a specific month"""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    query = '''
        SELECT SUM(quantity_units) 
        FROM daily_drug_usage 
        WHERE drug_name = ? AND strftime('%Y', date) = ? AND strftime('%m', date) = ?
    '''
    
    cursor.execute(query, (drug_name, str(year), f"{month:02d}"))
    result = cursor.fetchone()[0]
    conn.close()
    
    return result if result else 0.0

def create_availability_table(db_path: str):
    """Create table for monthly availability/stock"""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS monthly_availability (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            drug_name TEXT NOT NULL,
            year INTEGER NOT NULL,
            month INTEGER NOT NULL,
            availability_units REAL NOT NULL,
            availability_thousands REAL NOT NULL,
            consumption_units REAL NOT NULL,
            consumption_thousands REAL NOT NULL,
            safety_stock_ratio REAL NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(drug_name, year, month)
        )
    ''')
    
    # Create indexes
    cursor.execute('''
        CREATE INDEX IF NOT EXISTS idx_avail_drug ON monthly_availability(drug_name)
    ''')
    cursor.execute('''
        CREATE INDEX IF NOT EXISTS idx_avail_date ON monthly_availability(year, month)
    ''')
    cursor.execute('''
        CREATE INDEX IF NOT EXISTS idx_avail_drug_date ON monthly_availability(drug_name, year, month)
    ''')
    
    conn.commit()
    conn.close()

def generate_availability_data(db_path: str, start_year: int, end_year: int):
    """Generate monthly availability data for all drugs"""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    drugs = get_drug_list(db_path)
    
    print(f"Generating availability data for {len(drugs)} drugs...")
    print(f"Date range: {start_year} to {end_year}")
    
    total_records = 0
    
    for drug in drugs:
        for year in range(start_year, end_year + 1):
            for month in range(1, 13):
                # Get consumption for this month
                consumption = get_monthly_consumption(db_path, drug, year, month)
                
                # Generate availability (always higher than consumption)
                # Safety stock ratio between 1.2 and 2.5 (20-150% above consumption)
                safety_ratio = random.uniform(1.2, 2.5)
                
                # Add some randomness but ensure availability > consumption
                availability = consumption * safety_ratio
                
                # If consumption is 0, set a baseline availability
                if consumption == 0:
                    availability = random.uniform(1000, 5000)
                    safety_ratio = 0  # No safety ratio when no consumption
                
                availability_thousands = availability / 1000
                consumption_thousands = consumption / 1000
                
                # Insert or replace
                cursor.execute('''
                    INSERT OR REPLACE INTO monthly_availability 
                    (drug_name, year, month, availability_units, availability_thousands,
                     consumption_units, consumption_thousands, safety_stock_ratio)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', (drug, year, month, availability, availability_thousands,
                      consumption, consumption_thousands, safety_ratio))
                
                total_records += 1
    
    conn.commit()
    conn.close()
    
    print(f"Generated {total_records} monthly availability records")

def display_statistics(db_path: str):
    """Display statistics about the availability data"""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Total records
    cursor.execute('SELECT COUNT(*) FROM monthly_availability')
    total_records = cursor.fetchone()[0]
    
    # Total drugs
    cursor.execute('SELECT COUNT(DISTINCT drug_name) FROM monthly_availability')
    total_drugs = cursor.fetchone()[0]
    
    # Date range
    cursor.execute('SELECT MIN(year), MAX(year) FROM monthly_availability')
    year_range = cursor.fetchone()
    
    # Average safety stock ratio
    cursor.execute('SELECT AVG(safety_stock_ratio) FROM monthly_availability WHERE safety_stock_ratio > 0')
    avg_safety = cursor.fetchone()[0]
    
    # Top 5 drugs by availability
    cursor.execute('''
        SELECT drug_name, SUM(availability_units) as total 
        FROM monthly_availability 
        GROUP BY drug_name 
        ORDER BY total DESC 
        LIMIT 5
    ''')
    top_drugs = cursor.fetchall()
    
    # Check if any availability < consumption
    cursor.execute('''
        SELECT COUNT(*) FROM monthly_availability 
        WHERE availability_units < consumption_units
    ''')
    violations = cursor.fetchone()[0]
    
    conn.close()
    
    print("\nDatabase Statistics:")
    print(f"  Total records: {total_records}")
    print(f"  Total drugs: {total_drugs}")
    print(f"  Year range: {year_range[0]} to {year_range[1]}")
    print(f"  Average safety stock ratio: {avg_safety:.2f}")
    print(f"  Availability < consumption violations: {violations}")
    print("\nTop 5 drugs by total availability:")
    for drug, total in top_drugs:
        print(f"  {drug}: {total:,.0f} units")

def main():
    db_path = '/Users/mattia/Desktop/SIIAM/daily_drug_usage.db'
    
    # Date range: 2026-2027 (same as daily data)
    start_year = 2026
    end_year = 2027
    
    print("Creating monthly availability table...")
    create_availability_table(db_path)
    print("Table created successfully\n")
    
    print("Generating monthly availability data...")
    generate_availability_data(db_path, start_year, end_year)
    
    display_statistics(db_path)
    
    print(f"\nDatabase updated at: {db_path}")

if __name__ == '__main__':
    main()
