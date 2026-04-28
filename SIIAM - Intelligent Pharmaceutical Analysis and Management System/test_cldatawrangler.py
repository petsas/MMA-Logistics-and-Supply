from cldatawrangler import cldatawrangler

# Test della classe
csv_path = '/Users/mattia/Desktop/SIIAM/synthetic_monthly_data.csv'

# Crea istanza della classe
dw = cldatawrangler(csv_path)

# Mostra farmaci disponibili
print("Farmaci disponibili:")
print(dw.get_available_drugs()[:5])  # Mostra primi 5
print(f"Totale: {len(dw.get_available_drugs())} farmaci\n")

# Mostra range di date
print("Range di date:")
print(dw.get_date_range())
print()

# Test del metodo get_drug_timeseries
drug_name = "Abemaciclib"
max_year = 2023
max_month = 6

print(f"Serie temporale per {drug_name} fino a {max_year}-{max_month}:")
timeseries = dw.get_drug_timeseries(drug_name, max_year, max_month)
print(timeseries)
