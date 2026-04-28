import tkinter as tk
from tkinter import ttk, messagebox
import pandas as pd
from cldatawrangler import cldatawrangler
from clregressor import clregressor

class DrugForecastGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Drug Sales Forecast")
        self.root.geometry("900x700")
        
        # Initialize data wrangler
        self.csv_path = '/Users/mattia/Desktop/SIIAM/synthetic_monthly_data.csv'
        try:
            self.dw = cldatawrangler(self.csv_path)
            self.drugs = self.dw.get_available_drugs()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load data: {e}")
            self.drugs = []
        
        self.regressor = None
        
        self.create_widgets()
    
    def create_widgets(self):
        # Main container
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        
        # Title
        title_label = ttk.Label(main_frame, text="Drug Sales Analysis & Forecast", 
                                font=('Helvetica', 16, 'bold'))
        title_label.grid(row=0, column=0, pady=(0, 20))
        
        # Drug Selection Section
        drug_frame = ttk.LabelFrame(main_frame, text="Drug Selection", padding="10")
        drug_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        drug_frame.columnconfigure(1, weight=1)
        
        ttk.Label(drug_frame, text="Select Drug:").grid(row=0, column=0, sticky=tk.W)
        self.drug_var = tk.StringVar()
        self.drug_combo = ttk.Combobox(drug_frame, textvariable=self.drug_var, 
                                       values=self.drugs, state="readonly")
        self.drug_combo.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(10, 0))
        if self.drugs:
            self.drug_combo.current(0)
        
        # Data Extraction Section
        extract_frame = ttk.LabelFrame(main_frame, text="Extract Historical Data", padding="10")
        extract_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        extract_frame.columnconfigure(1, weight=1)
        
        ttk.Label(extract_frame, text="Max Year:").grid(row=0, column=0, sticky=tk.W)
        self.extract_year_var = tk.StringVar(value="2024")
        ttk.Entry(extract_frame, textvariable=self.extract_year_var, width=10).grid(
            row=0, column=1, sticky=tk.W, padx=(10, 20))
        
        ttk.Label(extract_frame, text="Max Month:").grid(row=0, column=2, sticky=tk.W)
        self.extract_month_var = tk.StringVar(value="6")
        ttk.Entry(extract_frame, textvariable=self.extract_month_var, width=10).grid(
            row=0, column=3, sticky=tk.W, padx=(10, 20))
        
        extract_btn = ttk.Button(extract_frame, text="Extract Data", 
                                command=self.extract_data)
        extract_btn.grid(row=0, column=4, padx=(10, 0))
        
        # Forecast Section
        forecast_frame = ttk.LabelFrame(main_frame, text="Generate Forecast", padding="10")
        forecast_frame.grid(row=3, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        forecast_frame.columnconfigure(1, weight=1)
        
        ttk.Label(forecast_frame, text="Target Year:").grid(row=0, column=0, sticky=tk.W)
        self.forecast_year_var = tk.StringVar(value="2025")
        ttk.Entry(forecast_frame, textvariable=self.forecast_year_var, width=10).grid(
            row=0, column=1, sticky=tk.W, padx=(10, 20))
        
        ttk.Label(forecast_frame, text="Target Month:").grid(row=0, column=2, sticky=tk.W)
        self.forecast_month_var = tk.StringVar(value="6")
        ttk.Entry(forecast_frame, textvariable=self.forecast_month_var, width=10).grid(
            row=0, column=3, sticky=tk.W, padx=(10, 20))
        
        forecast_btn = ttk.Button(forecast_frame, text="Generate Forecast", 
                                  command=self.generate_forecast)
        forecast_btn.grid(row=0, column=4, padx=(10, 0))
        
        # Results Display Section
        results_frame = ttk.LabelFrame(main_frame, text="Results", padding="10")
        results_frame.grid(row=4, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        results_frame.columnconfigure(0, weight=1)
        results_frame.rowconfigure(0, weight=1)
        main_frame.rowconfigure(4, weight=1)
        
        # Create notebook for tabs
        self.notebook = ttk.Notebook(results_frame)
        self.notebook.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Historical Data Tab
        self.historical_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.historical_tab, text="Historical Data")
        
        self.historical_text = tk.Text(self.historical_tab, wrap=tk.NONE, 
                                       font=('Courier', 9))
        self.historical_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Scrollbars for historical data
        h_scroll = ttk.Scrollbar(self.historical_tab, orient=tk.HORIZONTAL, 
                                  command=self.historical_text.xview)
        v_scroll = ttk.Scrollbar(self.historical_tab, orient=tk.VERTICAL, 
                                  command=self.historical_text.yview)
        h_scroll.grid(row=1, column=0, sticky=(tk.W, tk.E))
        v_scroll.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.historical_text.config(xscrollcommand=h_scroll.set, 
                                     yscrollcommand=v_scroll.set)
        
        self.historical_tab.columnconfigure(0, weight=1)
        self.historical_tab.rowconfigure(0, weight=1)
        
        # Forecast Tab
        self.forecast_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.forecast_tab, text="Forecast")
        
        self.forecast_text = tk.Text(self.forecast_tab, wrap=tk.NONE, 
                                     font=('Courier', 9))
        self.forecast_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Scrollbars for forecast
        h_scroll_f = ttk.Scrollbar(self.forecast_tab, orient=tk.HORIZONTAL, 
                                   command=self.forecast_text.xview)
        v_scroll_f = ttk.Scrollbar(self.forecast_tab, orient=tk.VERTICAL, 
                                   command=self.forecast_text.yview)
        h_scroll_f.grid(row=1, column=0, sticky=(tk.W, tk.E))
        v_scroll_f.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.forecast_text.config(xscrollcommand=h_scroll_f.set, 
                                   yscrollcommand=v_scroll_f.set)
        
        self.forecast_tab.columnconfigure(0, weight=1)
        self.forecast_tab.rowconfigure(0, weight=1)
        
        # Analysis Tab
        self.analysis_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.analysis_tab, text="Analysis")
        
        self.analysis_text = tk.Text(self.analysis_tab, wrap=tk.WORD, 
                                      font=('Courier', 9))
        self.analysis_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        v_scroll_a = ttk.Scrollbar(self.analysis_tab, orient=tk.VERTICAL, 
                                    command=self.analysis_text.yview)
        v_scroll_a.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.analysis_text.config(yscrollcommand=v_scroll_a.set)
        
        self.analysis_tab.columnconfigure(0, weight=1)
        self.analysis_tab.rowconfigure(0, weight=1)
    
    def extract_data(self):
        """Extract historical data for selected drug"""
        drug_name = self.drug_var.get()
        
        if not drug_name:
            messagebox.showwarning("Warning", "Please select a drug")
            return
        
        try:
            max_year = int(self.extract_year_var.get())
            max_month = int(self.extract_month_var.get())
        except ValueError:
            messagebox.showerror("Error", "Please enter valid year and month")
            return
        
        try:
            # Get timeseries
            timeseries = self.dw.get_drug_timeseries(drug_name, max_year, max_month)
            
            # Initialize regressor with this data
            self.regressor = clregressor(timeseries)
            
            # Calculate trend and seasonality
            analysis = self.regressor.calculate_trend_seasonality()
            
            # Display historical data
            self.display_historical_data(timeseries)
            
            # Display analysis
            self.display_analysis(analysis)
            
            messagebox.showinfo("Success", 
                              f"Extracted {len(timeseries)} months of data for {drug_name}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to extract data: {e}")
    
    def generate_forecast(self):
        """Generate forecast for selected drug"""
        if self.regressor is None:
            messagebox.showwarning("Warning", 
                                "Please extract historical data first")
            return
        
        try:
            target_year = int(self.forecast_year_var.get())
            target_month = int(self.forecast_month_var.get())
        except ValueError:
            messagebox.showerror("Error", "Please enter valid year and month")
            return
        
        try:
            # Generate forecast
            forecast = self.regressor.forecast(target_year, target_month)
            
            # Display forecast
            self.display_forecast(forecast)
            
            messagebox.showinfo("Success", 
                              f"Generated forecast for {len(forecast)} months")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate forecast: {e}")
    
    def display_historical_data(self, df):
        """Display historical data in text widget"""
        self.historical_text.delete(1.0, tk.END)
        
        # Format as table
        text = df.to_string(index=False)
        self.historical_text.insert(tk.END, text)
    
    def display_forecast(self, df):
        """Display forecast in text widget"""
        self.forecast_text.delete(1.0, tk.END)
        
        # Format as table
        text = df.to_string(index=False)
        self.forecast_text.insert(tk.END, text)
    
    def display_analysis(self, analysis):
        """Display analysis results in text widget"""
        self.analysis_text.delete(1.0, tk.END)
        
        text = f"Trend Analysis Results\n"
        text += f"=" * 50 + "\n\n"
        text += f"Trend Slope (monthly): {analysis['trend_slope']:.4f} thousands/month\n"
        text += f"Trend Intercept: {analysis['trend_intercept']:.4f}\n"
        text += f"Annual Trend: {analysis['trend_annual_percent']:.2f}%\n"
        text += f"R-squared: {analysis['r_squared']:.4f}\n\n"
        
        text += "Seasonal Pattern (monthly factors):\n"
        text += "-" * 50 + "\n"
        for month, factor in analysis['seasonal_pattern'].items():
            text += f"Month {month:2d}: {factor:+.4f}\n"
        
        self.analysis_text.insert(tk.END, text)

def main():
    root = tk.Tk()
    app = DrugForecastGUI(root)
    root.mainloop()

if __name__ == '__main__':
    main()
