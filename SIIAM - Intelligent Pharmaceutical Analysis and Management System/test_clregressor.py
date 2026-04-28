from cldatawrangler import cldatawrangler
from clregressor import clregressor

# Test delle classi insieme
csv_path = '/Users/mattia/Desktop/SIIAM/synthetic_monthly_data.csv'

# 1. Usa cldatawrangler per ottenere i dati filtrati
dw = cldatawrangler(csv_path)

drug_name = "Abemaciclib"
max_year = 2024
max_month = 6

print(f"Ottenendo serie temporale per {drug_name} fino a {max_year}-{max_month}...")
timeseries = dw.get_drug_timeseries(drug_name, max_year, max_month)
print(f"Dati storici: {len(timeseries)} mesi\n")

# 2. Usa clregressor per analizzare e prevedere
regressor = clregressor(timeseries)

print("Calcolando trend e stagionalità...")
analysis = regressor.calculate_trend_seasonality()

print(f"Risultati analisi:")
print(f"  Trend mensile: {analysis['trend_slope']:.4f} migliaia di unità/mese")
print(f"  Trend annuale: {analysis['trend_annual_percent']:.2f}%")
print(f"  R-squared: {analysis['r_squared']:.4f}")
print(f"\nPattern stagionale (fattori mensili):")
for month, factor in analysis['seasonal_pattern'].items():
    print(f"  Mese {month:2d}: {factor:+.4f}")

print("\n" + "="*60)

# 3. Genera previsioni
target_year = 2025
target_month = 6

print(f"\nGenerando previsioni fino a {target_year}-{target_month}...")
forecast = regressor.forecast(target_year, target_month)

print(f"\nPrevisioni ({len(forecast)} mesi):")
print(forecast.to_string(index=False))
