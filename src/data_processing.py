import pandas as pd
import numpy as np

def load_data(file_path_or_buffer):
    """
    Loads weather data from a CSV file path or file-like buffer.
    Returns a pandas DataFrame.
    """
    try:
        df = pd.read_csv(file_path_or_buffer)
        return df
    except Exception as e:
        raise ValueError(f"Error loading CSV file: {str(e)}")

def audit_data_quality(df):
    """
    Analyzes the DataFrame for quality issues.
    Returns a dictionary summarizing:
    - Total rows and columns
    - Missing value counts per column
    - Duplicate row counts
    - Data types
    """
    if df is None or df.empty:
        return {
            "total_rows": 0,
            "total_cols": 0,
            "missing_values": {},
            "duplicate_count": 0,
            "dtypes": {}
        }
        
    missing_values = df.isnull().sum().to_dict()
    duplicate_count = int(df.duplicated().sum())
    dtypes = {col: str(dtype) for col, dtype in df.dtypes.items()}
    
    return {
        "total_rows": len(df),
        "total_cols": len(df.columns),
        "missing_values": missing_values,
        "duplicate_count": duplicate_count,
        "dtypes": dtypes
    }

def validate_schema(df, required_columns=None):
    """
    Validates if the DataFrame contains required columns for analysis.
    If required_columns is None, uses default weather columns.
    Returns (is_valid, missing_columns)
    """
    if required_columns is None:
        required_columns = ["Date", "City", "Temperature_C", "Humidity_Percent", "Weather_Condition"]
        
    missing_columns = [col for col in required_columns if col not in df.columns]
    is_valid = len(missing_columns) == 0
    return is_valid, missing_columns

def clean_data(df, impute_strategy="median", drop_duplicates=True):
    """
    Cleans the weather data:
    1. Removes duplicate rows if specified.
    2. Imputes missing numerical values (Temperature_C, Humidity_Percent, etc.)
       based on the strategy ('mean', 'median', or 'ffill').
    3. Standardizes categorical columns (strips whitespace, capitalizes).
    4. Parses Date into datetime format.
    5. Engineers extra temporal features: Year, Month, Month_Name, Day_of_Week, Season.
    """
    if df is None or df.empty:
        return df
        
    # Copy to avoid modifying original dataframe
    cleaned_df = df.copy()
    
    # 1. Drop duplicates
    if drop_duplicates:
        cleaned_df = cleaned_df.drop_duplicates().reset_index(drop=True)
        
    # 2. Impute missing numerical values
    numerical_cols = cleaned_df.select_dtypes(include=[np.number]).columns
    for col in numerical_cols:
        if cleaned_df[col].isnull().any():
            if impute_strategy == "mean":
                fill_value = cleaned_df[col].mean()
                cleaned_df[col] = cleaned_df[col].fillna(fill_value)
            elif impute_strategy == "median":
                fill_value = cleaned_df[col].median()
                cleaned_df[col] = cleaned_df[col].fillna(fill_value)
            elif impute_strategy == "ffill":
                cleaned_df[col] = cleaned_df[col].fillna(method="ffill").fillna(method="bfill")
                
    # 3. Standardize text columns
    categorical_cols = cleaned_df.select_dtypes(include=["object", "category"]).columns
    for col in categorical_cols:
        if col != "Date":  # Handle date separately
            # Fill missing text with "Unknown" and standardize casing
            cleaned_df[col] = cleaned_df[col].fillna("Unknown").astype(str).str.strip().str.title()
            
    # 4. Parse Dates
    if "Date" in cleaned_df.columns:
        cleaned_df["Date"] = pd.to_datetime(cleaned_df["Date"], errors="coerce")
        # Drop rows where Date could not be parsed
        cleaned_df = cleaned_df.dropna(subset=["Date"]).reset_index(drop=True)
        
        # 5. Feature Engineering
        cleaned_df["Year"] = cleaned_df["Date"].dt.year
        cleaned_df["Month"] = cleaned_df["Date"].dt.month
        cleaned_df["Month_Name"] = cleaned_df["Date"].dt.strftime("%B")
        cleaned_df["Day_of_Week"] = cleaned_df["Date"].dt.strftime("%A")
        
        # If 'Season' doesn't exist, calculate based on Month (approximate Northern hemisphere)
        if "Season" not in cleaned_df.columns:
            def get_season(month):
                if month in [12, 1, 2]: return "Winter"
                elif month in [3, 4, 5]: return "Spring"
                elif month in [6, 7, 8]: return "Summer"
                else: return "Autumn"
            cleaned_df["Season"] = cleaned_df["Month"].apply(get_season)
            
    # Extra columns for deep analytical insight if numerical columns exist
    if "Temperature_C" in cleaned_df.columns and "Humidity_Percent" in cleaned_df.columns:
        # Apparent Temperature (simplified humidex or heat index)
        # T_app = T + 0.33 * e - 0.7 * WS - 4.0 (where e is water vapor pressure, but let's do a simple model)
        # For simplicity, let's create a Heat Index approximation or just a simple comfort index
        cleaned_df["Comfort_Index"] = cleaned_df.apply(
            lambda r: "Hot & Humid" if r["Temperature_C"] > 28 and r["Humidity_Percent"] > 60
            else ("Cold & Dry" if r["Temperature_C"] < 10 and r["Humidity_Percent"] < 40
            else "Comfortable"), axis=1
        )
        
    return cleaned_df
