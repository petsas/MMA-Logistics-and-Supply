# SIIAM - Sistema Intelligente di Analisi e Gestione Farmaceutica
## Project Summary

### Overview
SIIAM è un sistema completo per l'analisi e la gestione dell'uso quotidiano dei farmaci, con funzionalità di previsione delle vendite, gestione della disponibilità e generazione di report di approvvigionamento.

### Problem Statement
Le farmacie e gli ospedali necessitano di strumenti efficaci per:
- Monitorare l'uso quotidiano dei farmaci
- Prevedere i fabbisogni futuri
- Gestire gli stock in modo efficiente
- Generare report di approvvigionamento accurati

### Solution
SIIAM fornisce una soluzione integrata che combina:
- Database SQLite con dati storici e previsioni
- Interfaccia grafica Streamlit interattiva
- Algoritmi di previsione basati su trend e stagionalità
- Sistema di gestione della disponibilità con stock di sicurezza
- Generazione automatica di report PDF

### Key Components

#### 1. Database Structure
- **daily_drug_usage**: Dati giornalieri di consumo per 45 farmaci (2026-2027)
- **monthly_availability**: Disponibilità mensile con stock di sicurezza
- **daily_availability**: Disponibilità giornaliera calcolata
- **procurement_requests**: Richieste di approvvigionamento generate

#### 2. Data Processing
- Generazione di dati sintetici con trend e stagionalità
- Calcolo della disponibilità giornaliera come differenza tra disponibilità mensile e consumo cumulativo
- Previsioni basate su analisi di trend e stagionalità

#### 3. User Interface (Streamlit)
- Selezione del farmaco e intervallo di date
- Visualizzazione di dati giornalieri in tabelle e grafici
- Analisi di disponibilità vs consumo
- Simulazione di disponibilità con range di stock di sicurezza
- Generazione di report di approvvigionamento

### Target Users
- Farmacisti
- Gestori di magazzino farmaceutico
- Amministratori ospedalieri
- Responsabili approvvigionamento

### Value Proposition
- **Efficienza**: Automazione del monitoraggio e reportistica
- **Accuratezza**: Previsioni basate su dati storici
- **Flessibilità**: Parametri configurabili (stock di sicurezza)
- **Visibilità**: Dashboard interattiva con grafici dettagliati
- **Professionalità**: Report PDF generati automaticamente

### Technology Stack
- Python 3.9+
- SQLite per il database
- Streamlit per l'interfaccia web
- Pandas per la manipolazione dati
- Plotly per i grafici interattivi
- ReportLab per la generazione PDF

### Current Status
Il sistema è completamente funzionante con:
- 45 farmaci nel database
- Dati giornalieri per 2 anni (2026-2027)
- Interfaccia grafica moderna e responsive
- Tutte le funzionalità operative

### Future Enhancements
- Integrazione con sistemi ERP reali
- Machine learning per previsioni più accurate
- Allerte automatiche per stock bassi
- Dashboard multi-utente con autenticazione
- API per integrazione con altri sistemi
