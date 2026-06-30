import pandas as pd 

df=pd.read_csv('Zomato Dataset.csv') 

print(df.shape)

print(df.dtypes)

print(df.head())

print(df.isnull().sum())

# Check the range of values in key numeric columns
print("\nDelivery_person_Age range:", df["Delivery_person_Age"].min(), "to", df["Delivery_person_Age"].max())
print("Delivery_person_Ratings range:", df["Delivery_person_Ratings"].min(), "to", df["Delivery_person_Ratings"].max())

print("\nRestaurant_latitude range:", df["Restaurant_latitude"].min(), "to", df["Restaurant_latitude"].max())
print("Restaurant_longitude range:", df["Restaurant_longitude"].min(), "to", df["Restaurant_longitude"].max())

# How many rows have a negative coordinate (the sign-flip bug)?
print("\nRows with negative Restaurant_latitude:", (df["Restaurant_latitude"] < 0).sum())
print("Rows with negative Restaurant_longitude:", (df["Restaurant_longitude"] < 0).sum())
print("Rows with negative Delivery_location_latitude:", (df["Delivery_location_latitude"] < 0).sum())
print("Rows with negative Delivery_location_longitude:", (df["Delivery_location_longitude"] < 0).sum())

# Fix the sign-flip bug: take the absolute value so all coordinates are positive
df["Restaurant_latitude"] = df["Restaurant_latitude"].abs()
df["Restaurant_longitude"] = df["Restaurant_longitude"].abs()

# Confirm the fix worked
print("\nAfter fix - Restaurant_latitude range:", df["Restaurant_latitude"].min(), "to", df["Restaurant_latitude"].max())
print("After fix - Restaurant_longitude range:", df["Restaurant_longitude"].min(), "to", df["Restaurant_longitude"].max())
print("Rows still negative (latitude):", (df["Restaurant_latitude"] < 0).sum())

# Numeric columns: fill missing values with the median
df["Delivery_person_Age"] = df["Delivery_person_Age"].fillna(df["Delivery_person_Age"].median())
df["Delivery_person_Ratings"] = df["Delivery_person_Ratings"].fillna(df["Delivery_person_Ratings"].median())

# multiple_deliveries: missing likely means "0 extra deliveries" (a single order)
df["multiple_deliveries"] = df["multiple_deliveries"].fillna(0)

# Category columns: fill with "Unknown" so we don't invent data we don't have
df["Weather_conditions"] = df["Weather_conditions"].fillna("Unknown")
df["Road_traffic_density"] = df["Road_traffic_density"].fillna("Unknown")
df["Festival"] = df["Festival"].fillna("Unknown")
df["City"] = df["City"].fillna("Unknown")

# Confirm: how many missing values are left in total?
print("\nMissing values after cleanup:")
print(df.isnull().sum()) 


# Convert Order_Date from text into an actual date
df["Order_Date"] = pd.to_datetime(df["Order_Date"], format="%d-%m-%Y")

# Now that it's a real date, we can pull out the day of week
df["order_day_of_week"] = df["Order_Date"].dt.day_name()

# Convert Time_Orderd from text (e.g. "21:55") into just the hour number (e.g. 21)
# errors="coerce" means: if a value can't be converted, turn it into a missing value (NaT) instead of crashing
df["order_hour"] = pd.to_datetime(df["Time_Orderd"], format="%H:%M", errors="coerce").dt.hour

# Check what we created
print("\nSample of new columns:")
print(df[["Order_Date", "order_day_of_week", "Time_Orderd", "order_hour"]].head(10))

# How many missing values does our new order_hour column have?
print("\nMissing order_hour values:", df["order_hour"].isnull().sum())

# Look at rows where Time_Orderd has a value but order_hour is still missing
mismatch = df[df["Time_Orderd"].notnull() & df["order_hour"].isnull()]
print("Rows where Time_Orderd exists but order_hour failed to parse:", len(mismatch))
print(mismatch[["Time_Orderd", "order_hour"]].head(10))

# Check: are ALL the unparsed values decimals between 0 and 1?
import pandas as pd

mismatch = df[df["Time_Orderd"].notnull() & df["order_hour"].isnull()]

# Try converting Time_Orderd to a number directly - if it works, these are decimal fractions
numeric_check = pd.to_numeric(mismatch["Time_Orderd"], errors="coerce")
print("How many of the mismatched rows are valid decimal numbers?", numeric_check.notnull().sum())
print("Out of how many total mismatched rows?", len(mismatch))
print("\nMin and max of these decimal values:", numeric_check.min(), numeric_check.max())

def extract_hour(time_value):
    if pd.isnull(time_value):
        return None
    
    parsed = pd.to_datetime(time_value, format="%H:%M", errors="coerce")
    if pd.notnull(parsed):
        return parsed.hour
    
    try:
        decimal_value = float(time_value)
        if 0 <= decimal_value <= 1:
            hour = round(decimal_value * 24) % 24  # round() instead of int()
            return hour
    except (ValueError, TypeError):
        pass
    
    return None

# Re-apply with the fix
df["order_hour"] = df["Time_Orderd"].apply(extract_hour)

print("Missing order_hour after fix:", df["order_hour"].isnull().sum())
print("\nSample of previously broken rows, now fixed:")
print(df.loc[[28, 31, 38, 71], ["Time_Orderd", "order_hour"]])

# Fill missing order_hour with the most common hour (mode)
most_common_hour = df["order_hour"].mode()[0]
print("Most common order hour:", most_common_hour)

df["order_hour"] = df["order_hour"].fillna(most_common_hour)

# Final check across the whole dataset
print("\nFinal missing value check:")
print(df.isnull().sum()) 

import numpy as np

def haversine_distance(lat1, lon1, lat2, lon2):
    R = 6371  # Earth's radius in kilometers
    
    # Convert degrees to radians (the formula requires radians, not degrees)
    lat1, lon1, lat2, lon2 = map(np.radians, [lat1, lon1, lat2, lon2])
    
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    
    a = np.sin(dlat / 2)**2 + np.cos(lat1) * np.cos(lat2) * np.sin(dlon / 2)**2
    distance = R * 2 * np.arcsin(np.sqrt(a))
    
    return distance

# Apply it to every row to create a new distance_km column
df["distance_km"] = haversine_distance(
    df["Restaurant_latitude"], df["Restaurant_longitude"],
    df["Delivery_location_latitude"], df["Delivery_location_longitude"]
)

# Look at the result
print("Distance summary statistics:")
print(df["distance_km"].describe())

# How many rows currently have a restaurant latitude or longitude of exactly 0?
print("Rows with Restaurant_latitude == 0:", (df["Restaurant_latitude"] == 0).sum())
print("Rows with Restaurant_longitude == 0:", (df["Restaurant_longitude"] == 0).sum())

# If there are any, look at their resulting distance
zero_coord_rows = df[(df["Restaurant_latitude"] == 0) | (df["Restaurant_longitude"] == 0)]
print("\nDistance values for rows with a zero coordinate:")
print(zero_coord_rows[["Restaurant_latitude", "Restaurant_longitude", "Delivery_location_latitude", "Delivery_location_longitude", "distance_km"]])

# Flag rows where the restaurant coordinates are the broken (0,0)-cluster pattern
df["has_valid_distance"] = ~((df["Restaurant_latitude"] == 0) & (df["Restaurant_longitude"] == 0))

# Check how many rows are flagged as invalid
print("Rows with valid distance:", df["has_valid_distance"].sum())
print("Rows with invalid distance:", (~df["has_valid_distance"]).sum())

# Now look at distance stats using ONLY the valid rows
print("\nDistance stats (valid rows only):")
print(df.loc[df["has_valid_distance"], "distance_km"].describe())

# Save the cleaned dataset so we don't have to re-run all this cleaning every time
df.to_csv("zomato_cleaned.csv", index=False)
print("\nSaved cleaned data to zomato_cleaned.csv")