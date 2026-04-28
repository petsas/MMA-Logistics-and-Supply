import sqlite3
import pandas as pd

def update_monthly_availability(db_path: str, safety_stock_percent: float = 5):
    """
    Update monthly availability to be based on actual consumption + safety stock.
    Reduced to be much closer to daily consumption.
    
    Args:
        db_path: Path to SQLite database
        safety_stock_percent: Safety stock percentage (default 5%)
    """
    conn = sqlite3.connect(db_path)
    
    # Get all drugs
    drugs_df = pd.read_sql_query('SELECT DISTINCT drug_name FROM daily_drug_usage ORDER BY drug_name', conn)
    
    print(f"Updating monthly availability for {len(drugs_df)} drugs with {safety_stock_percent}% safety stock...")
    
    total_updated = 0
    
    for drug in drugs_df['drug_name']:
        # Get monthly consumption from daily data
        query = '''
            SELECT strftime('%Y', date) as year, strftime('%m', date) as month, 
                   SUM(quantity_units) as total_consumption,
                   AVG(quantity_units) as avg_daily_consumption
            FROM daily_drug_usage
            WHERE drug_name = ?
            GROUP BY strftime('%Y', date), strftime('%m', date)
            ORDER BY year, month
        '''
        
        monthly_consumption = pd.read_sql_query(query, conn, params=(drug,))
        
        for _, row in monthly_consumption.iterrows():
            year = int(row['year'])
            month = int(row['month'])
            consumption = row['total_consumption']
            avg_daily = row['avg_daily_consumption']
            
            # Calculate required availability based on total monthly consumption + small safety margin
            # This makes availability closer to consumption but with a small buffer
            required_availability = consumption * (1 + safety_stock_percent / 100)
            
            # Update monthly_availability table
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE monthly_availability
                SET availability_units = ?,
                    availability_thousands = ?,
                    consumption_units = ?,
                    consumption_thousands = ?,
                    safety_stock_ratio = ?
                WHERE drug_name = ? AND year = ? AND month = ?
            ''', (required_availability, required_availability / 1000,
                  consumption, consumption / 1000,
                  safety_stock_percent / 100,
                  drug, year, month))
            
            total_updated += 1
    
    conn.commit()
    conn.close()
    
    print(f"Updated {total_updated} monthly availability records")

def recalculate_daily_availability(db_path: str):
    """
    Recalculate daily availability based on updated monthly availability.
    """
    conn = sqlite3.connect(db_path)
    
    # Clear existing daily availability
    cursor = conn.cursor()
    cursor.execute('DELETE FROM daily_availability')
    conn.commit()
    
    # Get all drugs and dates
    drugs_df = pd.read_sql_query('SELECT DISTINCT drug_name FROM daily_drug_usage ORDER BY drug_name', conn)
    dates_df = pd.read_sql_query('SELECT DISTINCT date FROM daily_drug_usage ORDER BY date', conn)
    
    # Get monthly availability
    monthly_avail_df = pd.read_sql_query('SELECT * FROM monthly_availability', conn)
    
    # Get daily consumption
    daily_consumption_df = pd.read_sql_query('SELECT * FROM daily_drug_usage', conn)
    daily_consumption_df['date'] = pd.to_datetime(daily_consumption_df['date'])
    
    total_records = 0
    batch_data = []
    
    print("Recalculating daily availability...")
    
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
    """Display statistics about the updated data"""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Monthly availability statistics
    cursor.execute('''
        SELECT AVG(safety_stock_ratio) FROM monthly_availability 
        WHERE safety_stock_ratio > 0
    ''')
    avg_safety = cursor.fetchone()[0]
    
    # Daily availability statistics
    cursor.execute('SELECT AVG(daily_availability_units) FROM daily_availability')
    avg_daily_avail = cursor.fetchone()[0]
    
    cursor.execute('SELECT AVG(quantity_units) FROM daily_drug_usage')
    avg_consumption = cursor.fetchone()[0]
    
    # Check for negative values
    cursor.execute('SELECT COUNT(*) FROM daily_availability WHERE daily_availability_units < 0')
    negatives = cursor.fetchone()[0]
    
    conn.close()
    
    print("\nUpdated Database Statistics:")
    print(f"  Average safety stock ratio: {avg_safety:.2f}")
    print(f"  Average daily availability: {avg_daily_avail:,.0f} units")
    print(f"  Average daily consumption: {avg_consumption:,.0f} units")
    print(f"  Availability/Consumption ratio: {avg_daily_avail/avg_consumption if avg_consumption > 0 else 0:.2f}")
    print(f"  Negative values: {negatives}")

def main():
    db_path = '/Users/mattia/Desktop/SIIAM/daily_drug_usage.db'
    safety_stock_percent = 5
    
    print("Updating monthly availability data...")
    update_monthly_availability(db_path, safety_stock_percent)
    
    print("\nRecalculating daily availability...")
    recalculate_daily_availability(db_path)
    
    display_statistics(db_path)
    
    print(f"\nDatabase updated at: {db_path}")

if __name__ == '__main__':
    main()
