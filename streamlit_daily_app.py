import streamlit as st
import sqlite3
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime
from generate_procurement import generate_procurement_requests, create_procurement_table
import io
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet

# Page configuration
st.set_page_config(
    page_title="Daily Drug Usage",
    page_icon="📊",
    layout="wide"
)

# Custom CSS
st.markdown("""
<style>
    /* Global styles */
    .main {
        background-color: #f8f9fa;
    }
    
    /* Header styling */
    .main-header {
        font-size: 2.8rem;
        font-weight: 700;
        color: #1e3a8a;
        text-align: center;
        padding: 2rem 1rem;
        margin-bottom: 2rem;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.1);
    }
    
    /* Section headers */
    .section-header {
        font-size: 1.8rem;
        font-weight: 600;
        color: #1e3a8a;
        margin-top: 2.5rem;
        margin-bottom: 1.5rem;
        padding: 1rem;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        border-left: 4px solid #667eea;
        padding-left: 1rem;
    }
    
    /* Sidebar styling */
    .css-1d391kg {
        background-color: #ffffff;
        padding: 1rem;
    }
    
    .css-1v0mbdj {
        background-color: #f8f9fa;
    }
    
    /* Metric cards */
    [data-testid="stMetricValue"] {
        font-size: 1.5rem;
        font-weight: 600;
        color: #1e3a8a;
    }
    
    [data-testid="stMetricDelta"] {
        font-size: 0.9rem;
    }
    
    /* Dataframe styling */
    .stDataFrame {
        border-radius: 10px;
        overflow: hidden;
        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
    }
    
    /* Button styling */
    .stButton>button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.75rem 1.5rem;
        font-weight: 600;
        font-size: 1rem;
        transition: all 0.3s ease;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 12px rgba(0,0,0,0.15);
    }
    
    .stButton>button:active {
        transform: translateY(0);
    }
    
    /* Input styling */
    .stNumberInput>div>div>input {
        border-radius: 8px;
        border: 1px solid #e0e0e0;
    }
    
    .stDateInput>div>div>input {
        border-radius: 8px;
        border: 1px solid #e0e0e0;
    }
    
    /* Selectbox styling */
    .stSelectbox>div>div>select {
        border-radius: 8px;
        border: 1px solid #e0e0e0;
    }
    
    /* Info box styling */
    .stInfo {
        background-color: #e3f2fd;
        border-left: 4px solid #2196f3;
        border-radius: 8px;
        padding: 1rem;
    }
    
    /* Success box styling */
    .stSuccess {
        background-color: #e8f5e9;
        border-left: 4px solid #4caf50;
        border-radius: 8px;
        padding: 1rem;
    }
    
    /* Error box styling */
    .stError {
        background-color: #ffebee;
        border-left: 4px solid #f44336;
        border-radius: 8px;
        padding: 1rem;
    }
    
    /* Chart container */
    .plotly-graph-wrapper {
        border-radius: 12px;
        overflow: hidden;
        box-shadow: 0 4px 12px rgba(0,0,0,0.1);
    }
    
    /* Download button */
    .stDownloadButton>button {
        background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.75rem 1.5rem;
        font-weight: 600;
        font-size: 1rem;
        transition: all 0.3s ease;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    
    .stDownloadButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 12px rgba(0,0,0,0.15);
    }
</style>
""", unsafe_allow_html=True)

# Database path
DB_PATH = '/Users/mattia/Desktop/SIIAM/daily_drug_usage.db'

def get_drug_list():
    """Get list of drugs from database"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('SELECT DISTINCT drug_name FROM daily_drug_usage ORDER BY drug_name')
    drugs = [row[0] for row in cursor.fetchall()]
    conn.close()
    return drugs

def get_date_range():
    """Get min and max dates from database"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('SELECT MIN(date), MAX(date) FROM daily_drug_usage')
    min_date, max_date = cursor.fetchone()
    conn.close()
    return min_date, max_date

def query_drug_data(drug_name, start_date, end_date):
    """Query daily data for a specific drug and date range"""
    conn = sqlite3.connect(DB_PATH)
    
    query = '''
        SELECT drug_name, date, quantity_units, quantity_thousands
        FROM daily_drug_usage
        WHERE drug_name = ? AND date BETWEEN ? AND ?
        ORDER BY date
    '''
    
    df = pd.read_sql_query(query, conn, params=(drug_name, start_date, end_date))
    conn.close()
    
    # Convert date column to datetime
    df['date'] = pd.to_datetime(df['date'])
    
    return df

def query_monthly_availability(drug_name, start_date, end_date):
    """Query monthly availability data for a specific drug and date range"""
    conn = sqlite3.connect(DB_PATH)
    
    query = '''
        SELECT drug_name, year, month, availability_units, availability_thousands,
               consumption_units, consumption_thousands, safety_stock_ratio
        FROM monthly_availability
        WHERE drug_name = ? 
        ORDER BY year, month
    '''
    
    df = pd.read_sql_query(query, conn, params=(drug_name,))
    conn.close()
    
    # Create date column from year and month
    df['date'] = pd.to_datetime(df['year'].astype(str) + '-' + df['month'].astype(str) + '-01')
    
    # Filter by date range
    start_dt = pd.to_datetime(start_date)
    end_dt = pd.to_datetime(end_date)
    df = df[(df['date'] >= start_dt) & (df['date'] <= end_dt)]
    
    return df

def query_daily_availability(drug_name, start_date, end_date):
    """Query daily availability data for a specific drug and date range"""
    conn = sqlite3.connect(DB_PATH)
    
    query = '''
        SELECT drug_name, date, monthly_availability_units, cumulative_consumption_units,
               daily_availability_units, daily_availability_thousands
        FROM daily_availability
        WHERE drug_name = ? AND date BETWEEN ? AND ?
        ORDER BY date
    '''
    
    df = pd.read_sql_query(query, conn, params=(drug_name, start_date, end_date))
    conn.close()
    
    # Convert date column to datetime
    df['date'] = pd.to_datetime(df['date'])
    
    return df

def calculate_simulated_availability(drug_name, start_date, end_date, min_safety_stock, max_safety_stock):
    """
    Calculate simulated availability based on procurement requests with safety stock range.
    Ensures availability stays between min and max percentages of consumption.
    
    Args:
        drug_name: Name of the drug
        start_date: Start date
        end_date: End date
        min_safety_stock: Minimum safety stock percentage
        max_safety_stock: Maximum safety stock percentage
    
    Returns:
        DataFrame with simulated daily availability
    """
    conn = sqlite3.connect(DB_PATH)
    
    # Get daily consumption
    daily_consumption = pd.read_sql_query(
        '''SELECT date, quantity_units, quantity_thousands 
           FROM daily_drug_usage 
           WHERE drug_name = ? AND date BETWEEN ? AND ? 
           ORDER BY date''',
        conn, params=(drug_name, start_date, end_date)
    )
    daily_consumption['date'] = pd.to_datetime(daily_consumption['date'])
    
    # Get monthly availability (original)
    monthly_avail = pd.read_sql_query(
        '''SELECT year, month, availability_units 
           FROM monthly_availability 
           WHERE drug_name = ? 
           ORDER BY year, month''',
        conn, params=(drug_name,)
    )
    
    # Get original daily availability
    original_daily_avail = pd.read_sql_query(
        '''SELECT date, daily_availability_units 
           FROM daily_availability 
           WHERE drug_name = ? AND date BETWEEN ? AND ? 
           ORDER BY date''',
        conn, params=(drug_name, start_date, end_date)
    )
    original_daily_avail['date'] = pd.to_datetime(original_daily_avail['date'])
    
    conn.close()
    
    if daily_consumption.empty:
        return pd.DataFrame()
    
    # Calculate simulated availability
    result = []
    
    for _, daily_row in daily_consumption.iterrows():
        date = daily_row['date']
        year = date.year
        month = date.month
        consumption = daily_row['quantity_units']
        
        # Get monthly availability for this month (for comparison)
        if not monthly_avail.empty:
            month_avail = monthly_avail[(monthly_avail['year'] == year) & (monthly_avail['month'] == month)]
            monthly_avail_units = month_avail['availability_units'].values[0] if not month_avail.empty else 0
        else:
            monthly_avail_units = 0
        
        # Get original daily availability for this date
        orig_avail_row = original_daily_avail[original_daily_avail['date'] == date]
        original_daily_avail_units = orig_avail_row['daily_availability_units'].values[0] if not orig_avail_row.empty else 0
        
        # Calculate cumulative consumption in month
        month_start = date.replace(day=1)
        consumption_in_month = daily_consumption[
            (daily_consumption['date'] >= month_start) & 
            (daily_consumption['date'] <= date)
        ]['quantity_units'].sum()
        
        # Calculate what the monthly availability should be with safety stock
        # Get total consumption for the month to calculate required monthly availability
        month_end = (month_start + pd.DateOffset(months=1)) - pd.Timedelta(days=1)
        total_month_consumption = daily_consumption[
            (daily_consumption['date'] >= month_start) & 
            (daily_consumption['date'] <= month_end)
        ]['quantity_units'].sum()
        
        # Calculate min and max required monthly availability
        min_required_avail = total_month_consumption * (1 + min_safety_stock / 100)
        max_required_avail = total_month_consumption * (1 + max_safety_stock / 100)
        
        # Use the original monthly availability as the upper bound
        # But ensure it's not above the max required
        capped_monthly_avail = min(monthly_avail_units, max_required_avail)
        
        # Ensure it's at least the min required
        capped_monthly_avail = max(capped_monthly_avail, min_required_avail)
        
        # Simulated daily availability = what's left after consumption
        simulated_daily_avail = capped_monthly_avail - consumption_in_month
        simulated_daily_avail = max(0, simulated_daily_avail)
        
        result.append({
            'date': date,
            'consumption_units': consumption,
            'original_monthly_avail': monthly_avail_units,
            'capped_monthly_avail': capped_monthly_avail,
            'min_required_avail': min_required_avail,
            'max_required_avail': max_required_avail,
            'original_daily_avail': original_daily_avail_units,
            'simulated_daily_avail_units': simulated_daily_avail,
            'simulated_daily_avail_thousands': simulated_daily_avail / 1000
        })
    
    return pd.DataFrame(result)

# Main header
st.markdown('<div class="main-header">📊 Daily Drug Usage Analysis</div>', unsafe_allow_html=True)

# Get database info
try:
    drugs = get_drug_list()
    min_date, max_date = get_date_range()
except Exception as e:
    st.error(f"Error connecting to database: {e}")
    st.stop()

# Sidebar for controls
st.sidebar.header("Controls")

# Drug selection
st.sidebar.subheader("1. Select Drug")
selected_drug = st.sidebar.selectbox("Choose a drug", drugs)

# Date range selection
st.sidebar.subheader("2. Select Date Range")
col1, col2 = st.sidebar.columns(2)

with col1:
    start_date = st.date_input("Start Date", 
                               value=datetime.strptime(min_date, '%Y-%m-%d').date(),
                               min_value=datetime.strptime(min_date, '%Y-%m-%d').date(),
                               max_value=datetime.strptime(max_date, '%Y-%m-%d').date())

with col2:
    end_date = st.date_input("End Date", 
                             value=datetime.strptime(max_date, '%Y-%m-%d').date(),
                             min_value=datetime.strptime(min_date, '%Y-%m-%d').date(),
                             max_value=datetime.strptime(max_date, '%Y-%m-%d').date())

# Safety stock percentage input
st.sidebar.subheader("3. Safety Stock %")
min_safety_stock = st.sidebar.number_input("Min Safety Stock %", min_value=0, max_value=100, value=2)
max_safety_stock = st.sidebar.number_input("Max Safety Stock %", min_value=0, max_value=100, value=5)

# Procurement section
st.sidebar.subheader("4. Procurement Requests")
col5, col6 = st.sidebar.columns(2)
with col5:
    proc_year = st.number_input("Procurement Year", min_value=2026, max_value=2030, value=2028)
with col6:
    proc_month = st.number_input("Procurement Month", min_value=1, max_value=12, value=1)

procurement_btn = st.sidebar.button("Generate Procurement Report", type="primary")

# Query button
query_btn = st.sidebar.button("Query Data", type="primary")

# Procurement report section
if procurement_btn:
    try:
        csv_path = '/Users/mattia/Desktop/SIIAM/synthetic_monthly_data.csv'
        
        # Ensure procurement table exists
        create_procurement_table(DB_PATH)
        
        # Generate procurement requests for all drugs using max safety stock from search period
        with st.spinner("Generating procurement requests..."):
            generate_procurement_requests(DB_PATH, csv_path, proc_year, proc_month, max_safety_stock, None)
        
        # Query the results
        conn = sqlite3.connect(DB_PATH)
        query = '''
            SELECT drug_name, year, month, forecasted_consumption_units, 
                   forecasted_consumption_thousands, safety_stock_percent,
                   requested_quantity_units, requested_quantity_thousands
            FROM procurement_requests
            WHERE year = ? AND month = ?
            ORDER BY requested_quantity_units DESC
        '''
        procurement_df = pd.read_sql_query(query, conn, params=(proc_year, proc_month))
        conn.close()
        
        st.session_state.procurement_df = procurement_df
        st.session_state.procurement_year = proc_year
        st.session_state.procurement_month = proc_month
        st.session_state.procurement_safety_stock = max_safety_stock
        st.success(f"Generated procurement report for {proc_year}-{proc_month:02d} with {max_safety_stock}% safety stock")
        
    except Exception as e:
        st.error(f"Error generating procurement report: {e}")


# Display results
if query_btn or ('df' in st.session_state):
    if query_btn:
        try:
            df = query_drug_data(selected_drug, start_date, end_date)
            st.session_state.df = df
            st.session_state.selected_drug = selected_drug
            
            # Query daily availability
            daily_avail_df = query_daily_availability(selected_drug, start_date, end_date)
            st.session_state.daily_avail_df = daily_avail_df
            
            # Also query monthly availability for the chart
            monthly_avail_df = query_monthly_availability(selected_drug, start_date, end_date)
            st.session_state.monthly_avail_df = monthly_avail_df
            
            # Calculate simulated availability
            simulated_avail_df = calculate_simulated_availability(selected_drug, start_date, end_date, min_safety_stock, max_safety_stock)
            st.session_state.simulated_avail_df = simulated_avail_df
            
            st.success(f"Retrieved {len(df)} daily records and {len(daily_avail_df)} daily availability records for {selected_drug}")
        except Exception as e:
            st.error(f"Error querying data: {e}")
    
    if 'df' in st.session_state and st.session_state.df is not None:
        df = st.session_state.df
        daily_avail_df = st.session_state.get('daily_avail_df', None)
        monthly_avail_df = st.session_state.get('monthly_avail_df', None)
        simulated_avail_df = st.session_state.get('simulated_avail_df', None)
        
        # Display statistics
        st.markdown('<div class="section-header">📈 Statistics</div>', unsafe_allow_html=True)
        
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total Records", len(df))
        col2.metric("Total Units", f"{df['quantity_units'].sum():,.0f}")
        col3.metric("Avg Daily (units)", f"{df['quantity_units'].mean():,.0f}")
        col4.metric("Max Daily (units)", f"{df['quantity_units'].max():,.0f}")
        
        # Display table with daily availability
        st.markdown('<div class="section-header">📋 Daily Data Table with Availability</div>', unsafe_allow_html=True)
        
        # Merge daily data with daily availability
        if daily_avail_df is not None and not daily_avail_df.empty:
            df_display = df.copy()
            df_display = df_display.merge(
                daily_avail_df[['date', 'daily_availability_units', 'daily_availability_thousands', 
                               'monthly_availability_units', 'cumulative_consumption_units']],
                on='date',
                how='left'
            )
            
            # Reorder columns
            df_display = df_display[['drug_name', 'date', 'quantity_units', 'quantity_thousands', 
                                     'daily_availability_units', 'daily_availability_thousands',
                                     'monthly_availability_units', 'cumulative_consumption_units']]
            st.dataframe(df_display, use_container_width=True, height=300)
        else:
            st.dataframe(df, use_container_width=True, height=300)
        
        # Display chart
        st.markdown('<div class="section-header">📊 Usage Chart</div>', unsafe_allow_html=True)
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=df['date'],
            y=df['quantity_thousands'],
            mode='lines+markers',
            name='Daily Usage',
            line=dict(color='#1f77b4', width=1),
            marker=dict(size=4)
        ))
        
        # Add moving average (7-day)
        df['ma_7'] = df['quantity_thousands'].rolling(window=7, min_periods=1).mean()
        fig.add_trace(go.Scatter(
            x=df['date'],
            y=df['ma_7'],
            mode='lines',
            name='7-Day Moving Average',
            line=dict(color='#ff7f0e', width=2)
        ))
        
        fig.update_layout(
            title=f"Daily Usage - {st.session_state.selected_drug}",
            xaxis_title="Date",
            yaxis_title="Quantity (thousands)",
            hovermode='x unified',
            height=400,
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
        )
        st.plotly_chart(fig, use_container_width=True)
        
        # Weekly aggregation
        st.markdown('<div class="section-header">📅 Weekly Aggregation</div>', unsafe_allow_html=True)
        
        df_weekly = df.set_index('date').resample('W').agg({
            'quantity_units': 'sum',
            'quantity_thousands': 'sum'
        }).reset_index()
        
        fig_weekly = go.Figure()
        fig_weekly.add_trace(go.Bar(
            x=df_weekly['date'],
            y=df_weekly['quantity_thousands'],
            name='Weekly Total',
            marker_color='#2ca02c'
        ))
        
        fig_weekly.update_layout(
            title=f"Weekly Usage - {st.session_state.selected_drug}",
            xaxis_title="Date",
            yaxis_title="Quantity (thousands)",
            height=300
        )
        st.plotly_chart(fig_weekly, use_container_width=True)
        
        # Availability vs Consumption chart
        if daily_avail_df is not None and not daily_avail_df.empty:
            st.markdown('<div class="section-header">📦 Daily Availability vs Consumption</div>', unsafe_allow_html=True)
            
            fig_avail = go.Figure()
            
            # Add daily availability line
            fig_avail.add_trace(go.Scatter(
                x=daily_avail_df['date'],
                y=daily_avail_df['daily_availability_thousands'],
                mode='lines',
                name='Daily Availability',
                line=dict(color='#2ca02c', width=2)
            ))
            
            # Add daily consumption line
            fig_avail.add_trace(go.Scatter(
                x=df['date'],
                y=df['quantity_thousands'],
                mode='lines+markers',
                name='Daily Consumption',
                line=dict(color='#d62728', width=1),
                marker=dict(size=4)
            ))
            
            fig_avail.update_layout(
                title=f"Daily Availability vs Consumption - {st.session_state.selected_drug}",
                xaxis_title="Date",
                yaxis_title="Quantity (thousands)",
                hovermode='x unified',
                height=400,
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
            )
            st.plotly_chart(fig_avail, use_container_width=True)
        
        # Simulated Availability section
        if simulated_avail_df is not None and not simulated_avail_df.empty:
            st.markdown('<div class="section-header">🔮 Simulated Availability (with Safety Stock Range)</div>', unsafe_allow_html=True)
            
            # Display simulated availability table
            st.markdown('**Simulated Daily Availability Table**')
            st.dataframe(simulated_avail_df[['date', 'consumption_units', 'original_monthly_avail', 
                                              'capped_monthly_avail', 'min_required_avail', 'max_required_avail',
                                              'simulated_daily_avail_units']], 
                        use_container_width=True, height=300)
            
            # Simulated availability chart
            fig_sim = go.Figure()
            
            # Add original daily availability
            if daily_avail_df is not None and not daily_avail_df.empty:
                fig_sim.add_trace(go.Scatter(
                    x=daily_avail_df['date'],
                    y=daily_avail_df['daily_availability_thousands'],
                    mode='lines',
                    name='Original Daily Availability',
                    line=dict(color='#2ca02c', width=2, dash='dash')
                ))
            
            # Add simulated daily availability
            fig_sim.add_trace(go.Scatter(
                x=simulated_avail_df['date'],
                y=simulated_avail_df['simulated_daily_avail_thousands'],
                mode='lines',
                name=f'Simulated Availability ({min_safety_stock}-{max_safety_stock}% Safety Stock)',
                line=dict(color='#9467bd', width=2)
            ))
            
            # Add consumption
            fig_sim.add_trace(go.Scatter(
                x=df['date'],
                y=df['quantity_thousands'],
                mode='lines+markers',
                name='Daily Consumption',
                line=dict(color='#d62728', width=1),
                marker=dict(size=4)
            ))
            
            fig_sim.update_layout(
                title=f"Simulated vs Original Availability - {st.session_state.selected_drug}",
                xaxis_title="Date",
                yaxis_title="Quantity (thousands)",
                hovermode='x unified',
                height=400,
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
                yaxis_type="log"
            )
            st.plotly_chart(fig_sim, use_container_width=True)

# Display procurement report at the end
if 'procurement_df' in st.session_state and st.session_state.procurement_df is not None:
    st.markdown('<div class="section-header">📋 Procurement Report</div>', unsafe_allow_html=True)
    
    procurement_df = st.session_state.procurement_df
    proc_year = st.session_state.procurement_year
    proc_month = st.session_state.procurement_month
    proc_safety_stock = st.session_state.get('procurement_safety_stock', 5)
    
    # Display summary statistics
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Drugs", len(procurement_df))
    col2.metric("Total Requested", f"{procurement_df['requested_quantity_units'].sum():,.0f} units")
    col3.metric("Total Forecasted", f"{procurement_df['forecasted_consumption_units'].sum():,.0f} units")
    col4.metric("Safety Stock", f"{proc_safety_stock}%")
    
    # Display table
    st.markdown('**Procurement Requests Table**')
    display_df = procurement_df.copy()
    display_df.columns = ['Drug Name', 'Year', 'Month', 'Forecasted Consumption (units)', 
                          'Forecasted Consumption (thousands)', 'Safety Stock %',
                          'Requested Quantity (units)', 'Requested Quantity (thousands)']
    st.dataframe(display_df, use_container_width=True, height=400)
    
    # PDF Download
    st.markdown('**Download Report**')
    
    # Generate PDF using reportlab
    try:
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter)
        elements = []
        styles = getSampleStyleSheet()
        
        # Title
        title = Paragraph(f"Procurement Report - {proc_year}-{proc_month:02d}", styles['Title'])
        elements.append(title)
        elements.append(Spacer(1, 12))
        
        # Summary info
        summary_text = f"""
        <b>Safety Stock:</b> {proc_safety_stock}%<br/>
        <b>Total Requested:</b> {procurement_df['requested_quantity_units'].sum():,.0f} units<br/>
        <b>Total Forecasted:</b> {procurement_df['forecasted_consumption_units'].sum():,.0f} units<br/>
        <b>Total Drugs:</b> {len(procurement_df)}
        """
        summary = Paragraph(summary_text, styles['Normal'])
        elements.append(summary)
        elements.append(Spacer(1, 12))
        
        # Table data
        table_data = [['Drug Name', 'Year', 'Month', 'Forecasted (units)', 'Safety Stock %', 'Requested (units)']]
        for _, row in procurement_df.iterrows():
            table_data.append([
                row['drug_name'],
                row['year'],
                row['month'],
                f"{row['forecasted_consumption_units']:,.0f}",
                f"{row['safety_stock_percent']:.1f}%",
                f"{row['requested_quantity_units']:,.0f}"
            ])
        
        # Create table
        table = Table(table_data, repeatRows=1)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ]))
        elements.append(table)
        
        doc.build(elements)
        buffer.seek(0)
        pdf_bytes = buffer.getvalue()
        
        st.download_button(
            label="Download Report as PDF",
            data=pdf_bytes,
            file_name=f"procurement_report_{proc_year}_{proc_month:02d}.pdf",
            mime="application/pdf"
        )
    except Exception as e:
        st.error(f"Error generating PDF: {e}")
        # Fallback to HTML download
        html_table = display_df.to_html(index=False, classes='dataframe')
        html_content = f"""
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; }}
                h1 {{ color: #1f77b4; }}
                table {{ border-collapse: collapse; width: 100%; }}
                th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
                th {{ background-color: #f2f2f2; }}
            </style>
        </head>
        <body>
            <h1>Procurement Report - {proc_year}-{proc_month:02d}</h1>
            <p><strong>Safety Stock:</strong> {proc_safety_stock}%</p>
            <p><strong>Total Requested:</strong> {procurement_df['requested_quantity_units'].sum():,.0f} units</p>
            {html_table}
        </body>
        </html>
        """
        st.download_button(
            label="Download Report as HTML (PDF generation failed)",
            data=html_content,
            file_name=f"procurement_report_{proc_year}_{proc_month:02d}.html",
            mime="text/html"
        )

# Instructions
if 'df' not in st.session_state:
    st.info("👈 Use the sidebar to select a drug and date range, then click 'Query Data' to begin analysis.")
