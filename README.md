# Weather Pattern & Climate Analytics Dashboard ⛈️
### 🎓 Cognifyz Technologies Data Science Internship Portfolio Project
**Intern ID:** `CITS2983`  
**Development Stage:** Production-Ready & Verified  

---

## 📋 Project Overview
The **Weather Pattern & Climate Analytics Dashboard** is an end-to-end data analytics and engineering project developed to ingest, clean, audit, analyze, and visualize global weather observations. 

Built using **Python** and **Streamlit**, this application transforms raw, noisy meteorological data from multiple climate zones (Temperate Maritime, Humid Continental, Subtropical, and Hot Desert) into high-fidelity interactive visualizations, KPIs, and actionable operational insights. It serves as a proof-of-concept for municipal water systems, renewable solar/wind plants, agricultural firms, and infrastructure projects to mitigate weather risk.

---

## ⚡ Core Features

- 📂 **Multi-Source Data Ingestion:**
  - **Dynamic Ingestion:** Upload custom CSV files or instantly load the pre-configured global weather observation history.
  - **Schema Validation:** Automated schema checker that verifies essential parameters before letting the user run analytics.

- 🧼 **Data Quality & Cleaning Sandbox:**
  - **Side-by-Side Quality Audit:** Visual panels analyzing the dataset before and after processing.
  - **Null Imputation Suite:** Programmatically fills gaps in temperature and humidity readings using Mean, Median, or temporal Forward Fill.
  - **De-duplication:** Automated de-duplication to resolve sensor lag/sync errors.
  - **Standardization:** Resolves string inconsistencies (white spaces, casing anomalies).
  - **Feature Engineering:** Computes date metrics (`Year`, `Season`, `Month Name`, `Day of Week`) and indexes (`Comfort Index` representing human habitability).

- 🏢 **Executive KPI Dashboard:**
  - **Climatology Cards:** Real-time averages, absolute maximums, minimums, humidity margins, and cumulative rain volumes.
  - **Extreme Weather Tracker:** Automatically monitors days exceeding safety limits (heatwaves > 35°C, frosts < -2°C, gales > 45 km/h, and downpours > 30 mm).

- 📈 **High-Fidelity Visual Analytics:**
  - **Line Trends:** Temporal weekly and seasonal trends of temperature, pressure, wind speed, and humidity.
  - **Category Analysis:** Weather condition donut charts and box-plots mapping temperature variances across locations.
  - **Bivariate Scatter Plots:** Direct modeling of physical laws (e.g., thermodynamic relationship between Temperature and Pressure).
  - **Correlation Heatmaps:** Interactive Pearson correlation matrix identifying climatic couplings.

- 💡 **AI Operational Insights:**
  - Generates Natural Language business summaries dynamically from the filtered data.
  - Provides formal recommendations on HVAC grid resilience, drainage/stormwater capital expenditures, solar PV planning, and agricultural irrigation.

- 📥 **Interactive Table & Clean Export:**
  - Fast text-search filters through rows of clean data.
  - One-click downloads as **CSV** or **Excel (.xlsx)**.

---

## 🛠️ Technologies Used

- **Language:** Python 3.9+
- **Frontend Dashboard:** Streamlit (v1.30.0+)
- **Data Manipulation:** Pandas, NumPy
- **Interactive Visualization:** Plotly Express & Plotly Graph Objects
- **Traditional Plotting:** Matplotlib, Seaborn
- **Excel Engines:** Openpyxl

---

## 🗄️ Dataset Description
The default dataset is a multi-year, high-fidelity synthetic climate record spanning five global cities representing distinct planetary biomes:
1. **London (UK):** Temperate Maritime climate. Marked by mild summer averages, cool damp winters, and frequent light rain showers.
2. **New York (USA):** Humid Continental climate. Characterized by severe seasonal swings, hot summers, cold snowy winters, and heavy storm thresholds.
3. **Tokyo (Japan):** Humid Subtropical climate. Warm, wet summer monsoon months, typhoons, and mild winters.
4. **Sydney (Australia):** Southern Hemisphere Temperate climate. Reverse seasons (Winter in June-August, Summer in December-February) with mild winter averages.
5. **Cairo (Egypt):** Hot Desert climate. Characterized by high maximum temperatures, near-zero precipitation, and massive solar potential.

### Columns Included:
- `Date` (YYYY-MM-DD)
- `City` (Text)
- `Latitude` (Decimal Degree)
- `Climate_Zone` (Categorical)
- `Temperature_C` (Float, with missing values injected)
- `Humidity_Percent` (Float, with missing values injected)
- `Wind_Speed_kmh` (Float)
- `Precipitation_mm` (Float)
- `Cloud_Cover_Percent` (Integer)
- `Pressure_hPa` (Float)
- `Weather_Condition` (Categorical, with casing anomalies injected)
- `Season` (Categorical)

---

## 📂 Project Structure

```text
Weather_Pattern_Analysis/
├── app.py                      # Main Streamlit web application dashboard
├── requirements.txt            # Python dependencies list
├── README.md                   # Detailed project documentation (this file)
├── LICENSE                     # MIT Open Source License
├── .gitignore                  # Git untracked files specification
├── data/
│   └── weather_data.csv        # Core global climate dataset (generated)
├── src/
│   ├── __init__.py             # Module initializer
│   ├── dataset_generator.py    # Synthetic weather data engine
│   ├── data_processing.py      # Null imputation, cleaning, schema validation
│   ├── analytics.py            # Descriptive stats, KPIs, dynamic insights
│   └── visualizations.py       # Premium Plotly theme layouts and plots
├── screenshots/                # Application UI proof evidence
└── report/
    └── Project_Report.md       # Professional academic internship report
```

---

## 🚀 Installation & Setup

1. **Clone the Repository:**
   ```bash
   git clone <repository_url>
   cd Weather_Pattern_Analysis
   ```

2. **Create a Virtual Environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows, use: venv\Scripts\activate
   ```

3. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Generate the Dataset (Optional - app will do this automatically if missing):**
   ```bash
   python src/dataset_generator.py
   ```

5. **Run the Streamlit Dashboard:**
   ```bash
   streamlit run app.py
   ```
   *The application will open in your default browser at `http://localhost:8501/`.*

---

## 💡 Key Climate Insights Generated

- **Atmospheric Thermodynamics:** A moderate negative correlation exists between temperature and relative humidity. In warm climates like Cairo, as air temperatures peak, relative humidity drops, dramatically increasing cooling demands.
- **Physical Bivariate Proofs:** Severe precipitation events and storm conditions are highly correlated with drops in atmospheric pressure (typically < 1005 hPa), confirming physical cyclonic models.
- **Infrastructure Stressors:** Over **5% of the year** exhibits extreme weather patterns (e.g. frost in New York, gales in Sydney, heat waves > 35°C in Cairo), showing the necessity of climatological design safety coefficients.

---

## 🔮 Future Scope
1. **Machine Learning Weather Forecasting:** Integrating ARIMA or LSTM models to predict next week's temperature and rain probability directly in the dashboard.
2. **APIs for Live Observations:** Integrating open APIs (e.g., OpenWeatherMap) to allow users to compare the 5-year historical trends against current real-time observations in London, NY, and Tokyo.
3. **Carbon Offset Calculator:** Integrating local solar/wind outputs based on cloud cover to predict dynamic clean-energy margins.

---

### 👤 Author Credentials
- **Intern Name:** Data Analytics Intern
- **Intern ID:** `CITS2983`
- **Submission Date:** June 2026
- **Organization:** Cognifyz Technologies Internship Portfolio
