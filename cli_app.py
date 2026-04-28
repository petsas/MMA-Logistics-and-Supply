from cldatawrangler import cldatawrangler
from clregressor import clregressor

def print_header():
    print("\n" + "="*60)
    print("DRUG SALES ANALYSIS & FORECAST - CLI INTERFACE")
    print("="*60 + "\n")

def print_drugs_list(dw):
    drugs = dw.get_available_drugs()
    print("Available Drugs:")
    print("-" * 60)
    for i, drug in enumerate(drugs, 1):
        print(f"{i:3d}. {drug}")
    print()

def get_drug_selection(dw):
    drugs = dw.get_available_drugs()
    while True:
        print_drugs_list(dw)
        try:
            choice = input("Enter drug number (or 'q' to quit): ").strip()
            if choice.lower() == 'q':
                return None
            index = int(choice) - 1
            if 0 <= index < len(drugs):
                return drugs[index]
            else:
                print("Invalid selection. Please try again.\n")
        except ValueError:
            print("Invalid input. Please enter a number.\n")

def get_date_input(prompt, default_year=None, default_month=None):
    while True:
        if default_year and default_month:
            user_input = input(f"{prompt} (default: {default_year}-{default_month}): ").strip()
            if not user_input:
                return default_year, default_month
        else:
            user_input = input(f"{prompt} (format: YYYY-MM): ").strip()
        
        if user_input.lower() == 'q':
            return None, None
        
        try:
            parts = user_input.split('-')
            if len(parts) == 2:
                year = int(parts[0])
                month = int(parts[1])
                if 1 <= month <= 12:
                    return year, month
            print("Invalid format. Please use YYYY-MM (e.g., 2024-06)\n")
        except ValueError:
            print("Invalid input. Please use YYYY-MM format\n")

def display_historical_data(timeseries):
    print("\n" + "="*60)
    print("HISTORICAL DATA")
    print("="*60)
    print(timeseries.to_string(index=False))
    print()

def display_analysis(analysis):
    print("\n" + "="*60)
    print("TREND & SEASONALITY ANALYSIS")
    print("="*60)
    print(f"Trend Slope (monthly): {analysis['trend_slope']:.4f} thousands/month")
    print(f"Trend Intercept: {analysis['trend_intercept']:.4f}")
    print(f"Annual Trend: {analysis['trend_annual_percent']:.2f}%")
    print(f"R-squared: {analysis['r_squared']:.4f}")
    print()
    print("Seasonal Pattern (monthly factors):")
    print("-" * 60)
    for month, factor in analysis['seasonal_pattern'].items():
        print(f"Month {month:2d}: {factor:+.4f}")
    print()

def display_forecast(forecast):
    print("\n" + "="*60)
    print("FORECAST")
    print("="*60)
    print(forecast.to_string(index=False))
    print()

def main():
    csv_path = '/Users/mattia/Desktop/SIIAM/synthetic_monthly_data.csv'
    
    try:
        dw = cldatawrangler(csv_path)
    except Exception as e:
        print(f"Error loading data: {e}")
        return
    
    while True:
        print_header()
        
        # Drug selection
        drug_name = get_drug_selection(dw)
        if drug_name is None:
            print("Goodbye!")
            break
        
        print(f"\nSelected drug: {drug_name}")
        
        # Extract historical data
        print("\n--- Extract Historical Data ---")
        max_year, max_month = get_date_input("Enter max date for historical data", 
                                              default_year=2024, default_month=6)
        if max_year is None:
            continue
        
        try:
            timeseries = dw.get_drug_timeseries(drug_name, max_year, max_month)
            regressor = clregressor(timeseries)
            analysis = regressor.calculate_trend_seasonality()
            
            display_historical_data(timeseries)
            display_analysis(analysis)
            
            # Generate forecast
            print("\n--- Generate Forecast ---")
            target_year, target_month = get_date_input("Enter target date for forecast")
            if target_year is None:
                continue
            
            forecast = regressor.forecast(target_year, target_month)
            display_forecast(forecast)
            
        except Exception as e:
            print(f"Error: {e}\n")
        
        # Continue or exit
        choice = input("\nPress Enter to continue or 'q' to quit: ").strip()
        if choice.lower() == 'q':
            print("Goodbye!")
            break

if __name__ == '__main__':
    main()
