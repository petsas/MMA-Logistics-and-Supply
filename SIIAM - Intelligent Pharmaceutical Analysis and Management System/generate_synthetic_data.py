import csv
import random
import numpy as np
from datetime import datetime, timedelta
import math

def parse_percentage(value):
    """Parse percentage string like '20,5' or '-0,1' or '>100'"""
    if not value or value.strip() == '':
        return 0.0
    
    value = value.strip().replace(',', '.').replace('>', '')
    
    try:
        return float(value)
    except ValueError:
        return 0.0

def parse_number(value):
    """Parse number string like '134,3' or '11,4'"""
    if not value or value.strip() == '':
        return 0.0
    
    value = value.strip().replace(',', '.').replace('>', '')
    
    try:
        return float(value)
    except ValueError:
        return 0.0

def generate_seasonality(month, drug_name):
    """
    Generate realistic seasonality factor based on month and drug characteristics.
    Some drugs might have seasonal patterns.
    """
    # Base seasonality (1.0 = no seasonality)
    seasonality = 1.0
    
    # Winter months (Nov-Feb) - higher respiratory infections
    if month in [11, 12, 1, 2]:
        # Some immunomodulators might be used more in winter
        if any(keyword in drug_name.lower() for keyword in ['interferon', 'immuno', 'guselkumab', 'secukinumab', 'ixekizumab']):
            seasonality *= random.uniform(1.05, 1.15)
    
    # Spring/Summer months (Mar-Aug) - different patterns
    if month in [3, 4, 5, 6, 7, 8]:
        # Some drugs might have lower usage in summer
        if random.random() < 0.3:  # 30% chance of summer dip
            seasonality *= random.uniform(0.85, 0.95)
    
    # Add some random monthly variation
    monthly_variation = random.uniform(0.92, 1.08)
    
    return seasonality * monthly_variation

def generate_monthly_data(drug_name, baseline_quantity, annual_trend, start_date, num_months=36):
    """
    Generate synthetic monthly historical data for a drug.
    
    Args:
        drug_name: Name of the drug
        baseline_quantity: Base quantity (thousands of units)
        annual_trend: Annual percentage change (from Δ % 24-23)
        start_date: Start date for historical data
        num_months: Number of months to generate (default 36 = 3 years)
    
    Returns:
        List of dictionaries with monthly data
    """
    monthly_data = []
    
    # Convert annual trend to monthly trend
    monthly_trend = (1 + annual_trend / 100) ** (1/12) - 1
    
    # Add some randomness to the trend for each drug
    drug_trend_variance = random.uniform(0.9, 1.1)
    monthly_trend *= drug_trend_variance
    
    # Baseline in thousands
    current_quantity = baseline_quantity
    
    for i in range(num_months):
        date = start_date + timedelta(days=30 * i)
        month = date.month
        year = date.year
        
        # Apply trend
        current_quantity *= (1 + monthly_trend)
        
        # Apply seasonality
        seasonality = generate_seasonality(month, drug_name)
        
        # Add Gaussian noise (mean=0, std=2)
        noise = np.random.normal(0, 2)
        
        # Calculate final quantity
        final_quantity = current_quantity * seasonality + noise
        
        # Ensure positive values
        final_quantity = max(0.1, final_quantity)
        
        monthly_data.append({
            'drug_name': drug_name,
            'year': year,
            'month': month,
            'quantity_thousands': round(final_quantity, 2),
            'quantity_units': round(final_quantity * 1000, 0)  # Convert to actual units
        })
    
    return monthly_data

def read_drug_data(csv_path):
    """Read drug data from the CSV file"""
    drugs = []
    
    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        rows = list(reader)
    
    # Skip header row (first row)
    # Start from row 2 (index 1 in 0-based)
    for row in rows[1:]:
        if len(row) < 2:
            continue
        
        drug_name = row[0].strip()
        
        # Skip the ATC category row (starts with "L -")
        if drug_name.startswith('L -') or not drug_name:
            continue
        
        # Parse baseline quantity (column 2 - Spesa pro capite)
        baseline = parse_number(row[1]) if len(row) > 1 else 1.0
        
        # Parse annual trend (column 3 - Δ % 24-23)
        annual_trend = parse_percentage(row[2]) if len(row) > 2 else 0.0
        
        # If baseline is 0 or very small, use a default
        if baseline < 0.1:
            baseline = random.uniform(0.5, 2.0)
        
        drugs.append({
            'name': drug_name,
            'baseline': baseline,
            'annual_trend': annual_trend
        })
    
    return drugs

def main():
    input_csv = '/Users/mattia/Desktop/SIIAM/principi_attivi_sistemi.csv'
    output_csv = '/Users/mattia/Desktop/SIIAM/synthetic_monthly_data.csv'
    
    print("Reading drug data from CSV...")
    drugs = read_drug_data(input_csv)
    print(f"Found {len(drugs)} drugs")
    
    # Generate historical data starting from January 2022 (3 years before 2024)
    start_date = datetime(2022, 1, 1)
    num_months = 36  # 3 years of monthly data
    
    print(f"\nGenerating {num_months} months of historical data for each drug...")
    
    all_monthly_data = []
    
    for drug in drugs:
        print(f"  Generating data for: {drug['name']}")
        monthly_data = generate_monthly_data(
            drug_name=drug['name'],
            baseline_quantity=drug['baseline'],
            annual_trend=drug['annual_trend'],
            start_date=start_date,
            num_months=num_months
        )
        all_monthly_data.extend(monthly_data)
    
    # Sort by drug name, year, month
    all_monthly_data.sort(key=lambda x: (x['drug_name'], x['year'], x['month']))
    
    # Save to CSV
    print(f"\nSaving data to {output_csv}...")
    with open(output_csv, 'w', newline='', encoding='utf-8') as f:
        fieldnames = ['drug_name', 'year', 'month', 'quantity_thousands', 'quantity_units']
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        
        writer.writeheader()
        writer.writerows(all_monthly_data)
    
    print(f"Generated {len(all_monthly_data)} monthly records")
    print("Done!")

if __name__ == '__main__':
    main()
