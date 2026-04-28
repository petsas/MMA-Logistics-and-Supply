import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from cldatawrangler import cldatawrangler
from clregressor import clregressor

# Page configuration
st.set_page_config(
    page_title="Drug Sales Forecast",
    page_icon="💊",
    layout="wide"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .section-header {
        font-size: 1.5rem;
        font-weight: bold;
        color: #2c3e50;
        margin-top: 1.5rem;
        margin-bottom: 1rem;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'regressor' not in st.session_state:
    st.session_state.regressor = None
if 'timeseries' not in st.session_state:
    st.session_state.timeseries = None
if 'analysis' not in st.session_state:
    st.session_state.analysis = None

# Load data
@st.cache_resource
def load_data():
    csv_path = '/Users/mattia/Desktop/SIIAM/synthetic_monthly_data.csv'
    return cldatawrangler(csv_path)

try:
    dw = load_data()
    drugs = dw.get_available_drugs()
except Exception as e:
    st.error(f"Error loading data: {e}")
    st.stop()

# Main header
st.markdown('<div class="main-header">💊 Drug Sales Analysis & Forecast</div>', unsafe_allow_html=True)

# Sidebar for controls
st.sidebar.header("Controls")

# Drug selection
st.sidebar.subheader("1. Select Drug")
selected_drug = st.sidebar.selectbox("Choose a drug", drugs)

# Data extraction section
st.sidebar.subheader("2. Extract Historical Data")
col1, col2 = st.sidebar.columns(2)
with col1:
    extract_year = st.number_input("Max Year", min_value=2022, max_value=2024, value=2024)
with col2:
    extract_month = st.number_input("Max Month", min_value=1, max_value=12, value=6)

extract_btn = st.sidebar.button("Extract Data", type="primary")

# Forecast section
st.sidebar.subheader("3. Generate Forecast")
col3, col4 = st.sidebar.columns(2)
with col3:
    forecast_year = st.number_input("Target Year", min_value=2024, max_value=2030, value=2025)
with col4:
    forecast_month = st.number_input("Target Month", min_value=1, max_value=12, value=6)

forecast_btn = st.sidebar.button("Generate Forecast", type="primary")

# Extract data
if extract_btn:
    try:
        timeseries = dw.get_drug_timeseries(selected_drug, extract_year, extract_month)
        st.session_state.timeseries = timeseries
        
        regressor = clregressor(timeseries)
        analysis = regressor.calculate_trend_seasonality()
        
        st.session_state.regressor = regressor
        st.session_state.analysis = analysis
        
        st.success(f"Extracted {len(timeseries)} months of data for {selected_drug}")
    except Exception as e:
        st.error(f"Error extracting data: {e}")

# Generate forecast
if forecast_btn:
    if st.session_state.regressor is None:
        st.warning("Please extract historical data first")
    else:
        try:
            forecast = st.session_state.regressor.forecast(forecast_year, forecast_month)
            st.session_state.forecast = forecast
            st.success(f"Generated forecast for {len(forecast)} months")
        except Exception as e:
            st.error(f"Error generating forecast: {e}")

# Display results
if st.session_state.timeseries is not None:
    st.markdown('<div class="section-header">📊 Historical Data</div>', unsafe_allow_html=True)
    
    # Display table
    st.dataframe(st.session_state.timeseries, use_container_width=True)
    
    # Display chart
    fig_hist = go.Figure()
    fig_hist.add_trace(go.Scatter(
        x=st.session_state.timeseries['date'],
        y=st.session_state.timeseries['quantity_thousands'],
        mode='lines+markers',
        name='Historical Sales',
        line=dict(color='#1f77b4', width=2),
        marker=dict(size=6)
    ))
    fig_hist.update_layout(
        title=f"Historical Sales - {selected_drug}",
        xaxis_title="Date",
        yaxis_title="Quantity (thousands)",
        hovermode='x unified',
        height=400
    )
    st.plotly_chart(fig_hist, use_container_width=True)

if st.session_state.analysis is not None:
    st.markdown('<div class="section-header">📈 Trend & Seasonality Analysis</div>', unsafe_allow_html=True)
    
    analysis = st.session_state.analysis
    
    # Display metrics
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Trend (monthly)", f"{analysis['trend_slope']:.4f}", "thousands/month")
    col2.metric("Trend (annual)", f"{analysis['trend_annual_percent']:.2f}%")
    col3.metric("R-squared", f"{analysis['r_squared']:.4f}")
    col4.metric("Intercept", f"{analysis['trend_intercept']:.4f}")
    
    # Display seasonal pattern
    st.subheader("Seasonal Pattern")
    seasonal_df = pd.DataFrame.from_dict(analysis['seasonal_pattern'], orient='index', columns=['Factor'])
    seasonal_df.index.name = 'Month'
    seasonal_df = seasonal_df.reset_index()
    
    fig_seasonal = go.Figure()
    fig_seasonal.add_trace(go.Bar(
        x=seasonal_df['Month'],
        y=seasonal_df['Factor'],
        marker_color=['green' if x > 0 else 'red' for x in seasonal_df['Factor']]
    ))
    fig_seasonal.update_layout(
        title="Monthly Seasonal Factors",
        xaxis_title="Month",
        yaxis_title="Seasonal Factor",
        height=300
    )
    st.plotly_chart(fig_seasonal, use_container_width=True)

if 'forecast' in st.session_state and st.session_state.forecast is not None:
    st.markdown('<div class="section-header">🔮 Forecast</div>', unsafe_allow_html=True)
    
    forecast = st.session_state.forecast
    
    # Display table
    st.dataframe(forecast, use_container_width=True)
    
    # Display chart with confidence intervals
    fig_forecast = go.Figure()
    
    # Add confidence interval
    fig_forecast.add_trace(go.Scatter(
        x=forecast['year'].astype(str) + '-' + forecast['month'].astype(str),
        y=forecast['ci_upper_thousands'],
        mode='lines',
        line=dict(color='rgba(0,100,80,0.2)'),
        name='Upper CI',
        showlegend=False
    ))
    fig_forecast.add_trace(go.Scatter(
        x=forecast['year'].astype(str) + '-' + forecast['month'].astype(str),
        y=forecast['ci_lower_thousands'],
        mode='lines',
        line=dict(color='rgba(0,100,80,0.2)'),
        fill='tonexty',
        name='95% CI',
        showlegend=True
    ))
    
    # Add forecast line
    fig_forecast.add_trace(go.Scatter(
        x=forecast['year'].astype(str) + '-' + forecast['month'].astype(str),
        y=forecast['forecast_quantity_thousands'],
        mode='lines+markers',
        name='Forecast',
        line=dict(color='#ff7f0e', width=2, dash='dash'),
        marker=dict(size=8)
    ))
    
    # Add historical data if available
    if st.session_state.timeseries is not None:
        fig_forecast.add_trace(go.Scatter(
            x=st.session_state.timeseries['date'].dt.strftime('%Y-%m'),
            y=st.session_state.timeseries['quantity_thousands'],
            mode='lines+markers',
            name='Historical',
            line=dict(color='#1f77b4', width=2),
            marker=dict(size=6)
        ))
    
    fig_forecast.update_layout(
        title=f"Sales Forecast - {selected_drug}",
        xaxis_title="Date",
        yaxis_title="Quantity (thousands)",
        hovermode='x unified',
        height=400
    )
    st.plotly_chart(fig_forecast, use_container_width=True)

# Instructions
if st.session_state.timeseries is None:
    st.info("👈 Use the sidebar to select a drug and extract historical data to begin analysis.")
