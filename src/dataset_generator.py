import os
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

def generate_weather_dataset(output_path="data/weather_data.csv"):
    """
    Generates a realistic synthetic weather dataset for 5 global cities over 5 years.
    Cities: London, New York, Tokyo, Sydney, Cairo
    """
    print("Generating synthetic weather dataset...")
    
    # Create parent directory if it doesn't exist
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    np.random.seed(42)  # For reproducible results
    
    start_date = datetime(2021, 1, 1)
    end_date = datetime(2025, 12, 31)
    date_range = [start_date + timedelta(days=x) for x in range((end_date - start_date).days + 1)]
    
    cities = {
        "London": {
            "latitude": 51.5074,
            "climate": "Temperate Maritime",
            "base_temp": 11.5,
            "temp_amplitude": 8.5,
            "rain_prob": 0.40,
            "rain_intensity": 6.0,
            "base_humidity": 78,
            "base_wind": 16.0,
            "base_cloud": 65,
            "is_southern": False
        },
        "New York": {
            "latitude": 40.7128,
            "climate": "Humid Continental",
            "base_temp": 13.0,
            "temp_amplitude": 13.5,
            "rain_prob": 0.28,
            "rain_intensity": 12.0,
            "base_humidity": 65,
            "base_wind": 14.0,
            "base_cloud": 48,
            "is_southern": False
        },
        "Tokyo": {
            "latitude": 35.6762,
            "climate": "Humid Subtropical",
            "base_temp": 16.0,
            "temp_amplitude": 11.0,
            "rain_prob": 0.32,
            "rain_intensity": 14.0,
            "base_humidity": 70,
            "base_wind": 11.0,
            "base_cloud": 52,
            "is_southern": False
        },
        "Sydney": {
            "latitude": -33.8688,
            "climate": "Temperate/Subtropical",
            "base_temp": 18.5,
            "temp_amplitude": 5.5,
            "rain_prob": 0.26,
            "rain_intensity": 10.0,
            "base_humidity": 68,
            "base_wind": 15.0,
            "base_cloud": 42,
            "is_southern": True  # Southern Hemisphere - seasons inverted!
        },
        "Cairo": {
            "latitude": 30.0444,
            "climate": "Hot Desert",
            "base_temp": 23.0,
            "temp_amplitude": 10.0,
            "rain_prob": 0.02,
            "rain_intensity": 3.0,
            "base_humidity": 45,
            "base_wind": 13.0,
            "base_cloud": 12,
            "is_southern": False
        }
    }
    
    all_data = []
    
    for city_name, params in cities.items():
        for date in date_range:
            day_of_year = date.timetuple().tm_yday
            
            # Calculate seasonal effect using sine wave
            # If Southern Hemisphere, invert the seasonal cycle (add 182 days offset)
            phase_shift = 182 if params["is_southern"] else 0
            seasonal_factor = np.sin(2 * np.pi * (day_of_year - 80 + phase_shift) / 365.25)
            
            # Temperature model with seasonal trend and random noise
            temp_noise = np.random.normal(0, 2.5)
            temp = params["base_temp"] + (params["temp_amplitude"] * seasonal_factor) + temp_noise
            
            # Precipitation model
            # Rain probability increases slightly in winter/wet seasons
            season_rain_factor = 1.2 if (day_of_year > 300 or day_of_year < 90) and not params["is_southern"] else 1.0
            if params["is_southern"] and (120 < day_of_year < 270): # Southern winter
                season_rain_factor = 1.2
            
            actual_rain_prob = min(params["rain_prob"] * season_rain_factor, 0.95)
            is_raining = np.random.random() < actual_rain_prob
            
            if is_raining:
                # Gamma distribution for realistic rainfall amounts (mostly light, occasionally heavy)
                precipitation = np.random.gamma(shape=1.5, scale=params["rain_intensity"] / 1.5)
                precipitation = round(max(0.1, precipitation), 1)
            else:
                precipitation = 0.0
            
            # Humidity: higher when raining, higher in winter, lower in summer
            humidity_noise = np.random.normal(0, 5)
            rain_humidity_boost = 15 if precipitation > 0 else 0
            season_humidity_factor = 5 * np.cos(2 * np.pi * (day_of_year - 15 + phase_shift) / 365.25) # higher in winter
            humidity = params["base_humidity"] + rain_humidity_boost + season_humidity_factor + humidity_noise
            humidity = min(100, max(10, int(humidity)))
            
            # Cloud cover: higher when raining, correlated with humidity
            cloud_noise = np.random.normal(0, 10)
            rain_cloud_boost = 35 if precipitation > 0 else 0
            cloud_cover = params["base_cloud"] + rain_cloud_boost + (humidity - params["base_humidity"])*0.5 + cloud_noise
            cloud_cover = min(100, max(0, int(cloud_cover)))
            
            # Wind Speed: daily fluctuations, occasionally high (windy storm days)
            wind_noise = np.random.exponential(scale=5)
            wind_speed = params["base_wind"] + wind_noise - 2
            wind_speed = round(max(1.0, wind_speed), 1)
            
            # Atmospheric Pressure (hPa): standard mean 1013.25
            # Low pressure is correlated with rain and high wind
            pressure_noise = np.random.normal(0, 6)
            pressure_drop = - (precipitation * 0.8) - (wind_speed * 0.15)
            pressure = 1013.25 + pressure_drop + pressure_noise
            pressure = round(pressure, 1)
            
            # Determine Weather Condition
            if precipitation > 0:
                if temp <= 0:
                    condition = "Snowy"
                elif precipitation > 15:
                    condition = "Stormy"
                else:
                    condition = "Rainy"
            elif wind_speed > 35:
                condition = "Windy"
            elif cloud_cover > 75:
                condition = "Overcast"
            elif cloud_cover > 30:
                condition = "Cloudy"
            else:
                condition = "Sunny"
            
            # Determine Season based on date and hemisphere
            month = date.month
            if params["is_southern"]:
                if month in [12, 1, 2]: season = "Summer"
                elif month in [3, 4, 5]: season = "Autumn"
                elif month in [6, 7, 8]: season = "Winter"
                else: season = "Spring"
            else:
                if month in [12, 1, 2]: season = "Winter"
                elif month in [3, 4, 5]: season = "Spring"
                elif month in [6, 7, 8]: season = "Summer"
                else: season = "Autumn"
                
            all_data.append({
                "Date": date.strftime("%Y-%m-%d"),
                "City": city_name,
                "Latitude": params["latitude"],
                "Climate_Zone": params["climate"],
                "Temperature_C": round(temp, 1),
                "Humidity_Percent": humidity,
                "Wind_Speed_kmh": wind_speed,
                "Precipitation_mm": precipitation,
                "Cloud_Cover_Percent": cloud_cover,
                "Pressure_hPa": pressure,
                "Weather_Condition": condition,
                "Season": season
            })
            
    df = pd.DataFrame(all_data)
    
    # Introduce some artificial missing/messy values for demonstrating cleaning features!
    # About 1.5% missing temperature and humidity values, and some duplicate rows
    print("Introducing controlled anomalies for data cleaning demonstration...")
    
    # Missing values (avoiding first/last rows to make validation robust)
    temp_indices = np.random.choice(df.index[10:-10], size=int(len(df) * 0.015), replace=False)
    df.loc[temp_indices, "Temperature_C"] = np.nan
    
    humidity_indices = np.random.choice(df.index[10:-10], size=int(len(df) * 0.015), replace=False)
    df.loc[humidity_indices, "Humidity_Percent"] = np.nan
    
    # Add minor data inconsistencies (e.g. trailing whitespaces, lowercase conditions)
    inconsistent_indices = np.random.choice(df.index[10:-10], size=20, replace=False)
    df.loc[inconsistent_indices, "Weather_Condition"] = df.loc[inconsistent_indices, "Weather_Condition"].str.lower()
    
    # Add some duplicates
    dup_indices = np.random.choice(df.index[10:-10], size=15, replace=False)
    dup_rows = df.loc[dup_indices].copy()
    # shift date slightly or keep identical
    df = pd.concat([df, dup_rows], ignore_index=True)
    
    # Save to CSV
    df.to_csv(output_path, index=False)
    print(f"Dataset successfully created and saved to '{output_path}'. Total rows: {len(df)}")
    return df

if __name__ == "__main__":
    generate_weather_dataset()
