import pandas as pd
import numpy as np

def calculate_kpis(df):
    """
    Computes key performance indicators (KPIs) for the weather dashboard.
    """
    if df is None or df.empty:
        return {
            "avg_temp": 0.0,
            "max_temp": 0.0,
            "min_temp": 0.0,
            "avg_humidity": 0.0,
            "total_precip": 0.0,
            "avg_wind": 0.0,
            "dominant_condition": "N/A",
            "extreme_days": 0
        }
    
    kpis = {}
    
    # Temperature
    if "Temperature_C" in df.columns:
        kpis["avg_temp"] = float(df["Temperature_C"].mean())
        kpis["max_temp"] = float(df["Temperature_C"].max())
        kpis["min_temp"] = float(df["Temperature_C"].min())
    else:
        kpis["avg_temp"] = kpis["max_temp"] = kpis["min_temp"] = 0.0
        
    # Humidity
    kpis["avg_humidity"] = float(df["Humidity_Percent"].mean()) if "Humidity_Percent" in df.columns else 0.0
    
    # Wind Speed
    kpis["avg_wind"] = float(df["Wind_Speed_kmh"].mean()) if "Wind_Speed_kmh" in df.columns else 0.0
    
    # Precipitation
    kpis["total_precip"] = float(df["Precipitation_mm"].sum()) if "Precipitation_mm" in df.columns else 0.0
    
    # Dominant weather condition
    if "Weather_Condition" in df.columns:
        cond_counts = df["Weather_Condition"].value_counts()
        kpis["dominant_condition"] = cond_counts.index[0] if not cond_counts.empty else "N/A"
    else:
        kpis["dominant_condition"] = "N/A"
        
    # Extreme events: days where Temp > 35C (extreme heat), Temp < -2C (extreme cold), or Wind Speed > 45 km/h (gales), or Precipitation > 30mm (heavy downpour)
    extreme_mask = pd.Series(False, index=df.index)
    if "Temperature_C" in df.columns:
        extreme_mask = extreme_mask | (df["Temperature_C"] > 35) | (df["Temperature_C"] < -2)
    if "Wind_Speed_kmh" in df.columns:
        extreme_mask = extreme_mask | (df["Wind_Speed_kmh"] > 45)
    if "Precipitation_mm" in df.columns:
        extreme_mask = extreme_mask | (df["Precipitation_mm"] > 30)
        
    kpis["extreme_days"] = int(extreme_mask.sum())
    kpis["extreme_days_pct"] = float((kpis["extreme_days"] / len(df)) * 100) if len(df) > 0 else 0.0
    
    return kpis

def get_summary_statistics(df):
    """
    Generates summary statistics for numerical weather attributes.
    """
    numerical_cols = [col for col in ["Temperature_C", "Humidity_Percent", "Wind_Speed_kmh", 
                                      "Precipitation_mm", "Cloud_Cover_Percent", "Pressure_hPa"] 
                      if col in df.columns]
    
    if not numerical_cols:
        return pd.DataFrame()
        
    summary = df[numerical_cols].describe().T
    summary = summary.rename(columns={
        "count": "Total Readings",
        "mean": "Mean",
        "std": "Standard Deviation",
        "min": "Minimum",
        "25%": "25th Percentile",
        "50%": "Median",
        "75%": "75th Percentile",
        "max": "Maximum"
    })
    return summary

def analyze_trends(df, temporal_group="Month_Name"):
    """
    Analyzes weather metrics grouped by a temporal column (e.g. Month_Name, Season, Year).
    """
    needed_cols = [temporal_group, "Temperature_C", "Humidity_Percent", "Wind_Speed_kmh", "Precipitation_mm"]
    available_cols = [col for col in needed_cols if col in df.columns]
    
    if temporal_group not in available_cols:
        return pd.DataFrame()
        
    group_df = df[available_cols].groupby(temporal_group).agg({
        "Temperature_C": "mean" if "Temperature_C" in available_cols else None,
        "Humidity_Percent": "mean" if "Humidity_Percent" in available_cols else None,
        "Wind_Speed_kmh": "mean" if "Wind_Speed_kmh" in available_cols else None,
        "Precipitation_mm": ["mean", "sum"] if "Precipitation_mm" in available_cols else None
    })
    
    # Flatten multi-index columns
    group_df.columns = [
        f"{col[0]}_{col[1]}" if isinstance(col, tuple) and col[1] != "" else col 
        for col in group_df.columns
    ]
    group_df = group_df.reset_index()
    
    # If grouping by Month_Name, sort chronologically instead of alphabetically
    if temporal_group == "Month_Name":
        month_order = ["January", "February", "March", "April", "May", "June", 
                       "July", "August", "September", "October", "November", "December"]
        group_df[temporal_group] = pd.Categorical(group_df[temporal_group], categories=month_order, ordered=True)
        group_df = group_df.sort_values(temporal_group).reset_index(drop=True)
        
    # If grouping by Day_of_Week, sort chronologically
    if temporal_group == "Day_of_Week":
        days_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        group_df[temporal_group] = pd.Categorical(group_df[temporal_group], categories=days_order, ordered=True)
        group_df = group_df.sort_values(temporal_group).reset_index(drop=True)
        
    return group_df

def analyze_by_city(df):
    """
    Analyzes weather profiles across different cities.
    """
    if "City" not in df.columns:
        return pd.DataFrame()
        
    cols = ["City", "Temperature_C", "Humidity_Percent", "Wind_Speed_kmh", "Precipitation_mm", "Pressure_hPa", "Cloud_Cover_Percent"]
    cols = [c for c in cols if c in df.columns]
    
    city_summary = df[cols].groupby("City").agg({
        "Temperature_C": ["mean", "max", "min"],
        "Humidity_Percent": "mean",
        "Wind_Speed_kmh": "mean",
        "Precipitation_mm": "sum",
        "Pressure_hPa": "mean",
        "Cloud_Cover_Percent": "mean"
    })
    
    # Flatten columns
    city_summary.columns = [f"{col[0]}_{col[1]}" for col in city_summary.columns]
    city_summary = city_summary.reset_index()
    return city_summary

def get_correlation_matrix(df):
    """
    Calculates the correlation matrix of numerical features.
    """
    cols = ["Temperature_C", "Humidity_Percent", "Wind_Speed_kmh", "Precipitation_mm", "Cloud_Cover_Percent", "Pressure_hPa"]
    available = [c for c in cols if c in df.columns]
    
    if len(available) < 2:
        return pd.DataFrame()
        
    return df[available].corr()

def generate_business_insights(df):
    """
    Generates actionable climatological and operational insights dynamically from the dataset.
    This demonstrates real-world analytical logic for internships.
    """
    insights = []
    
    if df is None or df.empty:
        return ["No dataset loaded. Please load a dataset to generate insights."]
        
    # Insight 1: Temperature Extremes
    if "Temperature_C" in df.columns and "City" in df.columns:
        city_max = df.loc[df["Temperature_C"].idxmax()]
        city_min = df.loc[df["Temperature_C"].idxmin()]
        insights.append(
            f"**Extreme Temperature Range:** The absolute hottest temperature observed was **{city_max['Temperature_C']}°C** in **{city_max['City']}** (on {city_max['Date'].strftime('%Y-%m-%d') if isinstance(city_max['Date'], pd.Timestamp) else city_max['Date']}), "
            f"while the coldest was **{city_min['Temperature_C']}°C** in **{city_min['City']}** (on {city_min['Date'].strftime('%Y-%m-%d') if isinstance(city_min['Date'], pd.Timestamp) else city_min['Date']}). "
            f"This highlights the diverse microclimates present in your portfolio."
        )
        
        # Average temperature by city
        city_temps = df.groupby("City")["Temperature_C"].mean()
        hottest_city = city_temps.idxmax()
        coldest_city = city_temps.idxmin()
        insights.append(
            f"**Climatic Baseline:** On average, **{hottest_city}** is the warmest regional location with a mean temperature of **{city_temps[hottest_city]:.1f}°C**, "
            f"whereas **{coldest_city}** is the coolest, averaging **{city_temps[coldest_city]:.1f}°C**."
        )

    # Insight 2: Rainfall patterns & Agriculture/Drainage operations
    if "Precipitation_mm" in df.columns and "City" in df.columns:
        city_rain = df.groupby("City")["Precipitation_mm"].sum()
        max_rain_city = city_rain.idxmax()
        min_rain_city = city_rain.idxmin()
        insights.append(
            f"**Precipitation Dynamics:** **{max_rain_city}** recorded the highest cumulative precipitation at **{city_rain[max_rain_city]:,.1f} mm**, "
            f"representing high exposure to flood risk and high municipal stormwater demand. Conversely, **{min_rain_city}** represents a highly arid zone "
            f"with only **{city_rain[min_rain_city]:,.1f} mm** of rain, signaling high drought risks and irrigation dependencies."
        )
        
    # Insight 3: Correlation Insight
    if "Temperature_C" in df.columns and "Humidity_Percent" in df.columns:
        corr_val = df["Temperature_C"].corr(df["Humidity_Percent"])
        corr_desc = "strong negative" if corr_val < -0.5 else ("moderate negative" if corr_val < -0.2 else ("moderate positive" if corr_val > 0.2 else ("strong positive" if corr_val > 0.5 else "negligible")))
        insights.append(
            f"**Atmospheric Correlations:** There is a **{corr_desc} correlation ({corr_val:.2f})** between Temperature and Humidity. "
            + (f"As temperatures rise, relative humidity drops significantly, which typically increases evapotranspiration rates and cooling loads." if corr_val < -0.2 else "The correlation profile suggests unique local atmospheric interactions.")
        )
        
    # Insight 4: Extreme weather incidence
    kpis = calculate_kpis(df)
    extreme_count = kpis.get("extreme_days", 0)
    extreme_pct = kpis.get("extreme_days_pct", 0.0)
    if extreme_count > 0:
        insights.append(
            f"**Extreme Weather Exposure:** A total of **{extreme_count} days ({extreme_pct:.2f}% of the record)** fell into 'extreme weather' categories "
            f"(freezing temperatures below -2°C, scorching heat above 35°C, high gales > 45 km/h, or storms > 30 mm). "
            f"This requires infrastructure designed to withstand high climate variability."
        )
        
    # Insight 5: Weather Condition & Tourism / Renewable Energy Operation
    if "Weather_Condition" in df.columns:
        sunny_days = (df["Weather_Condition"] == "Sunny").sum()
        sunny_pct = (sunny_days / len(df)) * 100
        overcast_days = (df["Weather_Condition"] == "Overcast").sum()
        overcast_pct = (overcast_days / len(df)) * 100
        
        insights.append(
            f"**Solar and Cloud Potential:** Clear sunny conditions prevail in **{sunny_pct:.1f}%** of the historical observations, "
            f"presenting substantial potential for Solar PV solar power generation. Overcast conditions make up **{overcast_pct:.1f}%** of the time, "
            f"representing key baseline parameters for lighting designs and winter power generation challenges."
        )
        
    return insights
