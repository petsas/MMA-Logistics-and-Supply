import pandas as pd
import numpy as np
from scipy import stats
from typing import Dict, Tuple, Optional
from datetime import datetime

class clregressor:
    """
    Classe per l'analisi di regressione e previsione delle serie temporali dei farmaci.
    """
    
    def __init__(self, data: pd.DataFrame):
        """
        Costruttore che prende la tabella filtrata dalla classe cldatawrangler.
        
        Args:
            data: DataFrame con la serie temporale del farmaco (output da cldatawrangler.get_drug_timeseries)
        """
        self.data = data.copy()
        self.data = self.data.sort_values(['year', 'month'])
        self.data['date'] = pd.to_datetime(self.data['year'].astype(str) + '-' + self.data['month'].astype(str) + '-01')
        
        # Calcola il periodo in mesi dalla prima data
        self.data['period'] = range(len(self.data))
        
        # Variabili per memorizzare i risultati dell'analisi
        self.trend_slope = None
        self.trend_intercept = None
        self.seasonal_pattern = None
        self.fitted_values = None
        self.residuals = None
        
    def calculate_trend_seasonality(self) -> Dict:
        """
        Calcola trend e stagionalità dalla serie temporale.
        
        Returns:
            Dizionario con:
            - trend_slope: pendenza del trend (cambio mensile)
            - trend_intercept: intercetta del trend
            - seasonal_pattern: dizionario con fattori stagionali per ogni mese (1-12)
            - r_squared: coefficiente di determinazione
        """
        if len(self.data) < 12:
            raise ValueError("Servono almeno 12 mesi di dati per calcolare la stagionalità")
        
        quantities = self.data['quantity_thousands'].values
        periods = self.data['period'].values
        months = self.data['month'].values
        
        # 1. Calcolo del trend lineare
        slope, intercept, r_value, p_value, std_err = stats.linregress(periods, quantities)
        
        self.trend_slope = slope
        self.trend_intercept = intercept
        
        # Calcola valori del trend
        trend_values = slope * periods + intercept
        
        # 2. Calcolo della stagionalità
        # Rimuovi il trend per ottenere la componente stagionale + residuo
        detrended = quantities - trend_values
        
        # Calcola il fattore stagionale medio per ogni mese
        seasonal_factors = {}
        for month in range(1, 13):
            month_indices = np.where(months == month)[0]
            if len(month_indices) > 0:
                # Media dei valori detrended per questo mese
                seasonal_factors[month] = np.mean(detrended[month_indices])
            else:
                # Se non ci sono dati per questo mese, usa 0
                seasonal_factors[month] = 0.0
        
        self.seasonal_pattern = seasonal_factors
        
        # 3. Calcola i valori fitted (trend + stagionalità)
        fitted = trend_values.copy()
        for i, month in enumerate(months):
            fitted[i] += seasonal_factors[month]
        
        self.fitted_values = fitted
        self.residuals = quantities - fitted
        
        # Calcola R-squared
        ss_res = np.sum(self.residuals ** 2)
        ss_tot = np.sum((quantities - np.mean(quantities)) ** 2)
        r_squared = 1 - (ss_res / ss_tot) if ss_tot > 0 else 0
        
        return {
            'trend_slope': slope,
            'trend_intercept': intercept,
            'seasonal_pattern': seasonal_factors,
            'r_squared': r_squared,
            'trend_annual_percent': (slope * 12 / np.mean(quantities)) * 100 if np.mean(quantities) > 0 else 0
        }
    
    def forecast(self, target_year: int, target_month: int) -> pd.DataFrame:
        """
        Restituisce la previsione dei dati nei mesi futuri fino al mese/anno specificato.
        
        Args:
            target_year: Anno fino al quale calcolare la previsione
            target_month: Mese fino al quale calcolare la previsione
        
        Returns:
            DataFrame con le previsioni (year, month, forecast_quantity, confidence_interval_lower, confidence_interval_upper)
        """
        if self.trend_slope is None or self.seasonal_pattern is None:
            raise ValueError("Prima chiamare calculate_trend_seasonality()")
        
        # Trova l'ultima data nei dati storici
        last_date = self.data['date'].max()
        last_period = self.data['period'].max()
        
        # Calcola la data target
        target_date = pd.to_datetime(f"{target_year}-{target_month}-01")
        
        # Se la data target è nel passato, restituisci solo i dati storici
        if target_date <= last_date:
            raise ValueError(f"La data target {target_year}-{target_month} deve essere nel futuro rispetto all'ultimo dato ({last_date.strftime('%Y-%m')})")
        
        # Genera previsioni per tutti i mesi fino alla data target
        forecast_data = []
        
        current_date = last_date + pd.DateOffset(months=1)
        current_period = last_period + 1
        
        while current_date <= target_date:
            month = current_date.month
            year = current_date.year
            
            # Previsione base: trend + stagionalità
            forecast = self.trend_slope * current_period + self.trend_intercept
            forecast += self.seasonal_pattern[month]
            
            # Calcola intervallo di confidenza (basato sulla deviazione standard dei residui)
            std_residuals = np.std(self.residuals)
            ci_lower = forecast - 1.96 * std_residuals
            ci_upper = forecast + 1.96 * std_residuals
            
            # Assicura che i valori siano positivi
            forecast = max(0.1, forecast)
            ci_lower = max(0.1, ci_lower)
            
            forecast_data.append({
                'year': year,
                'month': month,
                'forecast_quantity_thousands': round(forecast, 2),
                'forecast_quantity_units': round(forecast * 1000, 0),
                'ci_lower_thousands': round(ci_lower, 2),
                'ci_upper_thousands': round(ci_upper, 2)
            })
            
            current_date += pd.DateOffset(months=1)
            current_period += 1
        
        forecast_df = pd.DataFrame(forecast_data)
        
        return forecast_df
    
    def get_fitted_values(self) -> pd.DataFrame:
        """
        Restituisce i valori fitted (trend + stagionalità) per i dati storici.
        
        Returns:
            DataFrame con i dati storici e i valori fitted
        """
        if self.fitted_values is None:
            raise ValueError("Prima chiamare calculate_trend_seasonality()")
        
        result = self.data.copy()
        result['fitted_quantity_thousands'] = self.fitted_values
        result['residual'] = self.residuals
        
        return result
