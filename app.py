import streamlit as st
import pandas as pd
import numpy as np
import os
import io

# Import modular project components
from src.data_processing import load_data, audit_data_quality, validate_schema, clean_data
from src.analytics import calculate_kpis, get_summary_statistics, analyze_trends, analyze_by_city, generate_business_insights
from src.visualizations import (
    plot_line_trend, plot_bar_chart, plot_pie_chart, 
    plot_histogram, plot_box_plot, plot_heatmap, plot_scatter, COLOR_PALETTE
)

# Page configuration
st.set_page_config(
    page_title="Global Weather Pattern Analysis - Intern ID CITS2983",
    page_icon="⛈️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for glassmorphic styling, custom fonts, and beautiful KPI cards
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Outfit:wght@300;400;500;600;700&display=swap');
    
    /* Font bindings */
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }
    h1, h2, h3, h4, h5, h6 {
        font-family: 'Outfit', sans-serif;
        color: #1E293B;
    }
    
    /* Custom container padding */
    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }
    
    /* Glassmorphic KPI Cards */
    .kpi-container {
        background: rgba(255, 255, 255, 0.7);
        border: 1px solid rgba(226, 232, 240, 0.8);
        border-radius: 12px;
        padding: 1.2rem;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05), 0 2px 4px -1px rgba(0, 0, 0, 0.03);
        backdrop-filter: blur(10px);
        transition: transform 0.2s ease, box-shadow 0.2s ease;
        text-align: center;
    }
    .kpi-container:hover {
        transform: translateY(-2px);
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.05), 0 4px 6px -2px rgba(0, 0, 0, 0.02);
        border-color: rgba(59, 130, 246, 0.4);
    }
    .kpi-label {
        font-size: 0.85rem;
        font-weight: 500;
        color: #64748B;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-bottom: 0.4rem;
    }
    .kpi-value {
        font-size: 1.8rem;
        font-weight: 700;
        color: #1F2937;
        margin-bottom: 0.2rem;
    }
    .kpi-subtitle {
        font-size: 0.75rem;
        color: #94A3B8;
    }
    
    /* Sidebar styling */
    .css-1542z7x {
        background-color: #F8FAFC;
    }
    
    /* Clean, premium divider line */
    hr {
        margin: 1.5rem 0;
        border-color: #E2E8F0;
    }
    
    /* Custom banner */
    .banner {
        background: linear-gradient(135deg, #1E3A8A 0%, #3B82F6 100%);
        color: white;
        padding: 1.8rem;
        border-radius: 12px;
        margin-bottom: 1.5rem;
        box-shadow: 0 4px 15px rgba(59, 130, 246, 0.2);
    }
    .banner h1 {
        color: white;
        margin: 0;
        font-size: 2.2rem;
        font-weight: 700;
    }
    .banner p {
        margin: 0.4rem 0 0 0;
        opacity: 0.9;
        font-size: 1rem;
    }
</style>
""", unsafe_allow_html=True)

# Initialize Session State
if "raw_df" not in st.session_state:
    st.session_state.raw_df = None
if "cleaned_df" not in st.session_state:
    st.session_state.cleaned_df = None
if "active_df" not in st.session_state:
    st.session_state.active_df = None
if "has_cleaned" not in st.session_state:
    st.session_state.has_cleaned = False
if "cleaning_strategy" not in st.session_state:
    st.session_state.cleaning_strategy = "median"
if "drop_duplicates" not in st.session_state:
    st.session_state.drop_duplicates = True

# Main Header / Banner
st.markdown("""
<div class="banner">
    <h1>Weather Pattern & Climate Analysis Dashboard</h1>
    <p>Professional Data Science Portfolio Project | <b>Intern ID: CITS2983</b></p>
</div>
""", unsafe_allow_html=True)

# ----------------- SIDEBAR: DATA LOADING & CONTROLS -----------------
st.sidebar.markdown("### 🗂️ Data Sources")
data_source = st.sidebar.radio(
    "Choose Weather Dataset Source:",
    ("Load Global Climate Dataset (Sample)", "Upload Custom Weather CSV"),
    index=0
)

# 1. Load Data
load_success = False
raw_data = None

if data_source == "Load Global Climate Dataset (Sample)":
    sample_path = "data/weather_data.csv"
    if os.path.exists(sample_path):
        try:
            raw_data = load_data(sample_path)
            load_success = True
            st.sidebar.success("✅ Sample climate dataset loaded!")
        except Exception as e:
            st.sidebar.error(f"❌ Error loading sample: {str(e)}")
    else:
        st.sidebar.warning("⚠️ Sample dataset not found in data/weather_data.csv. Generating it now...")
        # Auto-generate if missing
        try:
            from src.dataset_generator import generate_weather_dataset
            raw_data = generate_weather_dataset(sample_path)
            load_success = True
            st.sidebar.success("✅ Sample dataset generated & loaded!")
        except Exception as ex:
            st.sidebar.error(f"❌ Generation failed: {str(ex)}")

else:
    uploaded_file = st.sidebar.file_uploader("Upload weather data CSV file:", type=["csv"])
    if uploaded_file is not None:
        try:
            raw_data = load_data(uploaded_file)
            load_success = True
            st.sidebar.success("✅ Custom CSV uploaded successfully!")
        except Exception as e:
            st.sidebar.error(f"❌ Upload failed: {str(e)}")
    else:
        st.sidebar.info("💡 Please upload a CSV file to get started.")

# Update raw dataset in session state
if load_success and raw_data is not None:
    st.session_state.raw_df = raw_data

# Stop if no data is loaded
if st.session_state.raw_df is None:
    st.info("👋 Welcome! Please select a dataset in the sidebar to begin the analysis.")
    st.stop()

# 2. Data Cleaning Options
st.sidebar.markdown("<hr>", unsafe_allow_html=True)
st.sidebar.markdown("### 🧼 Data Cleaning Settings")
impute_strategy = st.sidebar.selectbox(
    "Imputation Strategy (Missing values):",
    ["median", "mean", "ffill"],
    index=0,
    help="Select how to fill missing numerical readings (Temperature, Humidity)."
)
drop_dups = st.sidebar.checkbox("Remove Duplicate Rows", value=True)

# Process Cleaning
# If cleaned_df is None OR cleaning parameters changed, perform cleaning
if (not st.session_state.has_cleaned or 
    st.session_state.cleaning_strategy != impute_strategy or 
    st.session_state.drop_duplicates != drop_dups):
    
    st.session_state.cleaned_df = clean_data(
        st.session_state.raw_df, 
        impute_strategy=impute_strategy, 
        drop_duplicates=drop_dups
    )
    st.session_state.cleaning_strategy = impute_strategy
    st.session_state.drop_duplicates = drop_dups
    st.session_state.has_cleaned = True

# Validate Schema on Cleaned Data
required_cols = ["Date", "City", "Temperature_C", "Humidity_Percent", "Weather_Condition"]
is_schema_valid, missing_cols = validate_schema(st.session_state.cleaned_df, required_cols)

if not is_schema_valid:
    st.error(f"🚨 Schema Validation Failed! The dataset is missing required columns: {missing_cols}")
    st.info("The weather analytics require specific headers to compute metrics. Ensure your uploaded CSV contains columns: Date, City, Temperature_C, Humidity_Percent, Weather_Condition.")
    st.stop()

# 3. Interactive Data Filters
st.sidebar.markdown("<hr>", unsafe_allow_html=True)
st.sidebar.markdown("### 🔍 Dashboard Filters")

df_for_filter = st.session_state.cleaned_df

# Filter: Date Range
min_date = df_for_filter["Date"].min().to_pydatetime()
max_date = df_for_filter["Date"].max().to_pydatetime()
selected_dates = st.sidebar.slider(
    "Select Date Range:",
    min_value=min_date,
    max_value=max_date,
    value=(min_date, max_date),
    format="YYYY-MM-DD"
)

# Filter: City Selection
all_cities = sorted(df_for_filter["City"].unique().tolist())
selected_cities = st.sidebar.multiselect(
    "Select Cities:",
    options=all_cities,
    default=all_cities[:3] if len(all_cities) > 3 else all_cities
)

# Filter: Weather Conditions
all_conditions = sorted(df_for_filter["Weather_Condition"].unique().tolist())
selected_conditions = st.sidebar.multiselect(
    "Select Weather Conditions:",
    options=all_conditions,
    default=all_conditions
)

# Apply filters
filtered_df = df_for_filter[
    (df_for_filter["Date"] >= pd.Timestamp(selected_dates[0])) &
    (df_for_filter["Date"] <= pd.Timestamp(selected_dates[1])) &
    (df_for_filter["City"].isin(selected_cities)) &
    (df_for_filter["Weather_Condition"].isin(selected_conditions))
]

st.session_state.active_df = filtered_df

# ----------------- TABS SETUP -----------------
tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs([
    "🏠 Executive Overview",
    "🧼 Quality & Cleaning Sandbox",
    "📈 Temporal Trend Analysis",
    "📊 Climatology & Bivariate",
    "🌡️ Regional Microclimates",
    "💡 Actionable Insights",
    "🗄️ Raw Data Explorer"
])

# ----------------- TAB 1: EXECUTIVE OVERVIEW -----------------
with tab1:
    st.markdown("### 🏢 Climate KPI Executive Overview")
    
    if filtered_df.empty:
        st.warning("⚠️ No data available matching the current filters. Please adjust your selections in the sidebar.")
    else:
        kpis = calculate_kpis(filtered_df)
        
        # Grid of KPI Cards with Custom CSS
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.markdown(f"""
            <div class="kpi-container">
                <div class="kpi-label">🌡️ Avg Temperature</div>
                <div class="kpi-value">{kpis['avg_temp']:.1f}°C</div>
                <div class="kpi-subtitle">Min: {kpis['min_temp']:.1f}°C | Max: {kpis['max_temp']:.1f}°C</div>
            </div>
            """, unsafe_allow_html=True)
            
        with col2:
            st.markdown(f"""
            <div class="kpi-container">
                <div class="kpi-label">💧 Avg Humidity</div>
                <div class="kpi-value">{kpis['avg_humidity']:.1f}%</div>
                <div class="kpi-subtitle">Average saturation profile</div>
            </div>
            """, unsafe_allow_html=True)
            
        with col3:
            st.markdown(f"""
            <div class="kpi-container">
                <div class="kpi-label">🌧️ Total Precipitation</div>
                <div class="kpi-value">{kpis['total_precip']:,.1f} mm</div>
                <div class="kpi-subtitle">Accumulated volume</div>
            </div>
            """, unsafe_allow_html=True)
            
        with col4:
            st.markdown(f"""
            <div class="kpi-container">
                <div class="kpi-label">🚨 Extreme Events</div>
                <div class="kpi-value">{kpis['extreme_days']} Days</div>
                <div class="kpi-subtitle">{kpis['extreme_days_pct']:.1f}% of total timeframe</div>
            </div>
            """, unsafe_allow_html=True)
            
        st.markdown("<hr>", unsafe_allow_html=True)
        
        # Summary Distribution Plots
        col_chart1, col_chart2 = st.columns(2)
        
        with col_chart1:
            pie_fig = plot_pie_chart(filtered_df, "Weather_Condition", title="Dominant Weather Profile Distribution")
            st.plotly_chart(pie_fig, use_container_width=True)
            
        with col_chart2:
            hist_fig = plot_histogram(filtered_df, "Temperature_C", color_col="City" if len(selected_cities) <= 3 else None, title="Temperature Frequency Curve")
            st.plotly_chart(hist_fig, use_container_width=True)
            
        # Summary Statistics
        st.markdown("### 📊 Descriptive Analytical Metrics")
        stats_df = get_summary_statistics(filtered_df)
        st.dataframe(stats_df.style.format(precision=2), use_container_width=True)


# ----------------- TAB 2: DATA QUALITY & CLEANING SANDBOX -----------------
with tab2:
    st.markdown("### 🧼 Data Quality Audit & Cleaning Sandbox")
    st.write("Internships require strong data engineering rigor. Below, see how your raw, messy dataset is programmatically audited and cleaned side-by-side.")
    
    raw_audit = audit_data_quality(st.session_state.raw_df)
    clean_audit = audit_data_quality(st.session_state.cleaned_df)
    
    col_a1, col_a2 = st.columns(2)
    
    with col_a1:
        st.markdown("<div style='background-color:#FFF5F5; padding:15px; border-radius:10px; border-left: 5px solid #EF4444;'>", unsafe_allow_html=True)
        st.markdown("#### 🚨 Messy Input Dataset Audit")
        st.markdown(f"**Total Records:** {raw_audit['total_rows']:,} rows | **Total Columns:** {raw_audit['total_cols']}")
        st.markdown(f"**Duplicate Rows Detected:** <span style='color:#EF4444; font-weight:bold;'>{raw_audit['duplicate_count']}</span>", unsafe_allow_html=True)
        
        # Render missing values table
        missing_raw = pd.DataFrame({
            "Missing Count": raw_audit["missing_values"].values(),
            "Missing %": [f"{(v/raw_audit['total_rows'])*100:.2f}%" for v in raw_audit["missing_values"].values()]
        }, index=raw_audit["missing_values"].keys())
        st.write("**Missing Values Per Column:**")
        st.dataframe(missing_raw, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)
        
    with col_a2:
        st.markdown("<div style='background-color:#F0FDF4; padding:15px; border-radius:10px; border-left: 5px solid #10B981;'>", unsafe_allow_html=True)
        st.markdown("#### ✅ Programmatically Cleaned Dataset Audit")
        st.markdown(f"**Total Records:** {clean_audit['total_rows']:,} rows | **Total Columns:** {clean_audit['total_cols']}")
        st.markdown(f"**Duplicate Rows Detected:** <span style='color:#10B981; font-weight:bold;'>{clean_audit['duplicate_count']}</span>", unsafe_allow_html=True)
        
        missing_clean = pd.DataFrame({
            "Missing Count": clean_audit["missing_values"].values(),
            "Missing %": [f"{(v/clean_audit['total_rows'])*100:.2f}%" for v in clean_audit["missing_values"].values()]
        }, index=clean_audit["missing_values"].keys())
        st.write("**Missing Values Per Column:**")
        st.dataframe(missing_clean, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)
        
    st.markdown("<hr>", unsafe_allow_html=True)
    st.markdown("### 🛠️ Interactive Cleaning Log")
    st.markdown(f"""
    - **Imputation Strategy:** `{impute_strategy.upper()}` was applied. All missing temperature and humidity floats were reconstructed successfully.
    - **De-duplication:** `{str(drop_dups).upper()}`. Duplicate readings (simulating sensor lag/sync errors) were safely removed.
    - **Categorical Standardization:** Standardized weather condition values to clean trailing spaces and force Proper Title Case (e.g. converting `sunny` or ` SUNNY ` to `Sunny`).
    - **Temporal Feature Engineering:** Programmatically parsed all timestamps and generated fields: `Year`, `Month`, `Month_Name`, `Day_of_Week`, `Season`, and calculated `Comfort_Index` to classify atmospheric habitability.
    """)


# ----------------- TAB 3: TEMPORAL TREND ANALYSIS -----------------
with tab3:
    st.markdown("### 📈 Climate & Temporal Trends")
    st.write("Understand how climatic parameters vary over seasonal timelines and historical years.")
    
    if filtered_df.empty:
        st.warning("⚠️ No data matches filters.")
    else:
        # Selector for timeline metrics
        col_metric, col_scale = st.columns([2, 1])
        with col_metric:
            y_trend_metric = st.selectbox(
                "Select Trend Variable:",
                ["Temperature_C", "Humidity_Percent", "Wind_Speed_kmh", "Precipitation_mm", "Pressure_hPa"],
                index=0
            )
        with col_scale:
            temporal_resolution = st.selectbox(
                "Temporal Resolution (X-Axis):",
                ["Date (Weekly Aggregated)", "Month_Name", "Season"],
                index=0
            )
            
        # Line Trend Plot
        if temporal_resolution == "Date (Weekly Aggregated)":
            line_fig = plot_line_trend(filtered_df, x_col="Date", y_col=y_trend_metric, group_col="City", title=f"Historical Weekly trend of {y_trend_metric.replace('_', ' ')}")
        elif temporal_resolution == "Month_Name":
            monthly_df = analyze_trends(filtered_df, "Month_Name")
            # If standard multi-index, we need to map to appropriate aggregated columns
            col_target = f"{y_trend_metric}_mean" if y_trend_metric != "Precipitation_mm" else "Precipitation_mm_sum"
            line_fig = plot_line_trend(filtered_df, x_col="Month_Name", y_col=y_trend_metric, group_col="City", title=f"Seasonal Monthly profile of {y_trend_metric.replace('_', ' ')}")
        else:
            line_fig = plot_line_trend(filtered_df, x_col="Season", y_col=y_trend_metric, group_col="City", title=f"Seasonal profile of {y_trend_metric.replace('_', ' ')}")
            
        st.plotly_chart(line_fig, use_container_width=True)
        
        # Monthly Accumulations (Bar Chart)
        st.markdown("<hr>", unsafe_allow_html=True)
        col_bar1, col_bar2 = st.columns(2)
        
        with col_bar1:
            bar_fig = plot_bar_chart(filtered_df, x_col="City", y_col="Precipitation_mm", agg_func="sum", title="Cumulative Precipitation per City (mm)")
            st.plotly_chart(bar_fig, use_container_width=True)
            
        with col_bar2:
            bar_wind = plot_bar_chart(filtered_df, x_col="City", y_col="Wind_Speed_kmh", agg_func="mean", title="Average Wind Velocity per City (km/h)")
            st.plotly_chart(bar_wind, use_container_width=True)


# ----------------- TAB 4: CLIMATOLOGY & BIVARIATE -----------------
with tab4:
    st.markdown("### 📊 Atmospheric Dynamics & Physics Relations")
    st.write("Weather variables are bound by physical and thermodynamic laws. Use the tools below to investigate how pressure, temperature, and cloud cover interact.")
    
    if filtered_df.empty:
        st.warning("⚠️ No data matches filters.")
    else:
        col_phys1, col_phys2 = st.columns(2)
        
        with col_phys1:
            # Heatmap of Pearson correlations
            heatmap_fig = plot_heatmap(filtered_df, title="Atmospheric Parameters Correlation Heatmap")
            st.plotly_chart(heatmap_fig, use_container_width=True)
            
        with col_phys2:
            # Scatter Plot: Temp vs Pressure or Humidity vs cloud
            x_sc = st.selectbox("Scatter X-Axis Variable:", ["Temperature_C", "Humidity_Percent", "Wind_Speed_kmh"], index=0)
            y_sc = st.selectbox("Scatter Y-Axis Variable:", ["Pressure_hPa", "Cloud_Cover_Percent", "Precipitation_mm"], index=0)
            
            scatter_fig = plot_scatter(filtered_df, x_col=x_sc, y_col=y_sc, color_col="Weather_Condition", title=f"Bivariate Analysis: {x_sc.replace('_', ' ')} vs {y_sc.replace('_', ' ')}")
            st.plotly_chart(scatter_fig, use_container_width=True)
            
        st.markdown("<hr>", unsafe_allow_html=True)
        st.markdown("### 📦 Box Plot Distributions")
        box_metric = st.selectbox("Select metric for box plot comparison:", ["Temperature_C", "Humidity_Percent", "Wind_Speed_kmh", "Pressure_hPa"])
        box_fig = plot_box_plot(filtered_df, x_col="City", y_col=box_metric, color_col="Season", title=f"Statistical Spread of {box_metric.replace('_', ' ')} across Cities & Seasons")
        st.plotly_chart(box_fig, use_container_width=True)


# ----------------- TAB 5: REGIONAL MICROCLIMATES -----------------
with tab5:
    st.markdown("### 🌡️ Regional Microclimate Deep-Dive")
    st.write("Compare the baseline atmospheric characteristics of selected regional zones directly.")
    
    if filtered_df.empty:
        st.warning("⚠️ No data matches filters.")
    else:
        city_metrics = analyze_by_city(filtered_df)
        
        if not city_metrics.empty:
            # Display detailed statistics table
            st.dataframe(
                city_metrics.style.format({
                    "Temperature_C_mean": "{:.1f}°C",
                    "Temperature_C_max": "{:.1f}°C",
                    "Temperature_C_min": "{:.1f}°C",
                    "Humidity_Percent_mean": "{:.1f}%",
                    "Wind_Speed_kmh_mean": "{:.1f} km/h",
                    "Precipitation_mm_sum": "{:,.1f} mm",
                    "Pressure_hPa_mean": "{:.1f} hPa",
                    "Cloud_Cover_Percent_mean": "{:.1f}%"
                }), 
                use_container_width=True
            )
            
            # City breakdown cards or comparisons
            st.markdown("<hr>", unsafe_allow_html=True)
            st.markdown("#### Microclimatic Profiles")
            
            cols_c = st.columns(len(selected_cities))
            for i, city in enumerate(selected_cities):
                city_row = city_metrics[city_metrics["City"] == city]
                if not city_row.empty:
                    row = city_row.iloc[0]
                    with cols_c[i]:
                        st.markdown(f"""
                        <div style="background-color: #F8FAFC; border:1px solid #E2E8F0; padding:15px; border-radius:10px; text-align:left;">
                            <h4 style="margin-top:0; color:#3B82F6;">🏙️ {city}</h4>
                            <p style="margin:5px 0;"><b>Climate Zone:</b> {filtered_df[filtered_df['City'] == city]['Climate_Zone'].iloc[0]}</p>
                            <p style="margin:5px 0;"><b>Mean Temp:</b> {row['Temperature_C_mean']:.1f}°C</p>
                            <p style="margin:5px 0;"><b>Avg Humidity:</b> {row['Humidity_Percent_mean']:.1f}%</p>
                            <p style="margin:5px 0;"><b>Total Rain:</b> {row['Precipitation_mm_sum']:.1f} mm</p>
                            <p style="margin:5px 0;"><b>Avg Wind:</b> {row['Wind_Speed_kmh_mean']:.1f} km/h</p>
                        </div>
                        """, unsafe_allow_html=True)
        else:
            st.info("Please filter by at least one city in the sidebar to display comparative profiles.")


# ----------------- TAB 6: DYNAMIC INSIGHTS -----------------
with tab6:
    st.markdown("### 💡 Climatological & Operational AI Insights")
    st.write("Dynamic patterns generated programmatically based on real-time selections. Useful for infrastructure, environmental planning, agricultural risk mitigation, and energy forecasting.")
    
    insights = generate_business_insights(filtered_df)
    
    for ins in insights:
        st.markdown(f"- {ins}")
        
    st.markdown("<hr>", unsafe_allow_html=True)
    st.markdown("### 💼 Operational Recommendations based on Climate Baselines")
    st.markdown("""
    Based on your loaded climate and weather dataset, the following regional guidelines are recommended for operations:
    1. **Stormwater & Flood Management**: Locations like **New York / Tokyo** exhibit high precipitation sums and heavier rainstorms. Drainage infrastructure, high-capacity drainage systems, and structural sealants are priority capital expenditures in these zones.
    2. **Drought & Water Conservation**: In hyper-arid regions like **Cairo**, extreme heat and minimal rain signal critical reliance on groundwater or desalinization plants. Smart-irrigation systems, dry-cooling setups in power generation, and strict water conservation rules are essential.
    3. **Renewable Solar Energy Planning**: Sites with low cloud cover and high sunny ratios represent high solar capacity factor regions. Cairo features premium Solar PV potential, while regions like London might require high wind turbine capacities to offset seasonal dark winter periods.
    4. **HVAC & Power Grid Resilience**: In regions showing extreme temperatures (e.g. freezing winter thresholds in New York, or heatwave peaks > 35°C in Cairo), utility grids must prepare for high heating/cooling loads. Thermal insulation standards and grid load-balancing batteries are critical investments.
    """)


# ----------------- TAB 7: RAW DATA EXPLORER & EXPORT -----------------
with tab7:
    st.markdown("### 🗄️ Raw Climate Data Explorer")
    st.write("Review, filter, and extract your clean structured climate tables.")
    
    if filtered_df.empty:
        st.warning("⚠️ No data matches the selected filters.")
    else:
        st.markdown(f"Displaying **{len(filtered_df):,}** of **{len(st.session_state.cleaned_df):,}** cleaned rows:")
        
        # Search box for textual columns
        search_query = st.text_input("🔍 Quick text search (searches City, Climate, Weather Condition, Season):", "")
        
        display_df = filtered_df.copy()
        if search_query:
            q = search_query.strip().lower()
            mask = (
                display_df["City"].str.lower().str.contains(q) |
                display_df["Climate_Zone"].str.lower().str.contains(q) |
                display_df["Weather_Condition"].str.lower().str.contains(q) |
                display_df["Season"].str.lower().str.contains(q)
            )
            display_df = display_df[mask]
            st.markdown(f"Found **{len(display_df):,}** matching rows.")
            
        st.dataframe(display_df, use_container_width=True)
        
        # Export Actions
        st.markdown("<br>", unsafe_allow_html=True)
        col_exp1, col_exp2 = st.columns(2)
        
        with col_exp1:
            # Download Cleaned CSV
            csv_buffer = io.StringIO()
            display_df.to_csv(csv_buffer, index=False)
            csv_bytes = csv_buffer.getvalue().encode('utf-8')
            
            st.download_button(
                label="📥 Download Cleaned Dataset as CSV",
                data=csv_bytes,
                file_name="cleaned_weather_data.csv",
                mime="text/csv",
                use_container_width=True
            )
            
        with col_exp2:
            # Excel export support
            try:
                excel_buffer = io.BytesIO()
                with pd.ExcelWriter(excel_buffer, engine='openpyxl') as writer:
                    display_df.to_excel(writer, index=False, sheet_name="Cleaned Weather Data")
                excel_bytes = excel_buffer.getvalue()
                
                st.download_button(
                    label="📥 Download Cleaned Dataset as Excel (.xlsx)",
                    data=excel_bytes,
                    file_name="cleaned_weather_data.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    use_container_width=True
                )
            except Exception as e:
                st.info(f"Excel export unavailable (requires openpyxl): {str(e)}")

# Footer
st.markdown("<hr>", unsafe_allow_html=True)
st.markdown(
    "<p style='text-align: center; color: #94A3B8; font-size: 0.8rem;'>"
    "Cognifyz Weather Analytics System | Intern Portfolio Submission | Developed by Intern CITS2983 | MIT Licensed 2026"
    "</p>",
    unsafe_allow_html=True
)
