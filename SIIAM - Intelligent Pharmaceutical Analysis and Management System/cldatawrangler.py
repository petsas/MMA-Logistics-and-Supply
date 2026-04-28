import csv
import pandas as pd
from datetime import datetime
from typing import List, Dict, Optional

class cldatawrangler:
    """
    Classe per manipolare e analizzare i dati storici dei farmaci.
    """
    
    def __init__(self, csv_path: str):
        """
        Costruttore che carica l'intera tabella dal file CSV.
        
        Args:
            csv_path: Percorso del file CSV con i dati sintetici
        """
        self.csv_path = csv_path
        self.data = self._load_data()
        
    def _load_data(self) -> pd.DataFrame:
        """
        Carica i dati dal file CSV in un DataFrame pandas.
        
        Returns:
            DataFrame con i dati caricati
        """
        try:
            df = pd.read_csv(self.csv_path)
            # Converti year e month in interi se necessario
            df['year'] = df['year'].astype(int)
            df['month'] = df['month'].astype(int)
            # Crea colonna data per facilitare i filtri
            df['date'] = pd.to_datetime(df['year'].astype(str) + '-' + df['month'].astype(str) + '-01')
            return df
        except Exception as e:
            raise ValueError(f"Errore nel caricamento del file CSV: {e}")
    
    def get_drug_timeseries(self, drug_name: str, max_year: int, max_month: int) -> pd.DataFrame:
        """
        Restituisce la serie temporale di un farmaco fino a un mese specifico.
        
        Args:
            drug_name: Nome del farmaco
            max_year: Anno massimo (inclusivo)
            max_month: Mese massimo (inclusivo)
        
        Returns:
            DataFrame con la serie temporale del farmaco fino al mese specificato,
            ordinato per data crescente
        """
        # Filtra per nome del farmaco
        drug_data = self.data[self.data['drug_name'] == drug_name].copy()
        
        if drug_data.empty:
            raise ValueError(f"Farmaco '{drug_name}' non trovato nei dati")
        
        # Filtra fino al mese massimo
        max_date = pd.to_datetime(f"{max_year}-{max_month}-01")
        drug_data = drug_data[drug_data['date'] <= max_date]
        
        # Ordina per data
        drug_data = drug_data.sort_values('date')
        
        # Seleziona colonne rilevanti
        result = drug_data[['drug_name', 'year', 'month', 'quantity_thousands', 'quantity_units', 'date']]
        
        return result
    
    def get_available_drugs(self) -> List[str]:
        """
        Restituisce la lista dei farmaci disponibili nel dataset.
        
        Returns:
            Lista dei nomi dei farmaci
        """
        return sorted(self.data['drug_name'].unique().tolist())
    
    def get_date_range(self) -> Dict[str, str]:
        """
        Restituisce il range di date disponibile nel dataset.
        
        Returns:
            Dizionario con 'min_date' e 'max_date'
        """
        min_date = self.data['date'].min()
        max_date = self.data['date'].max()
        return {
            'min_date': min_date.strftime('%Y-%m'),
            'max_date': max_date.strftime('%Y-%m')
        }
