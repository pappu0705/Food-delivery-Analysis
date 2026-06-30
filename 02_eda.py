import pandas as pd

# Load the already-cleaned dataset (no need to re-clean anything)
df = pd.read_csv("zomato_cleaned.csv")

# Quick sanity check - did it load correctly with all our derived columns?
print("Shape:", df.shape)
print("\nColumns:", df.columns.tolist())

# Only use rows where distance is actually trustworthy
valid_df = df[df["has_valid_distance"]]

# Correlation between distance and delivery time
correlation = valid_df["distance_km"].corr(valid_df["Time_taken (min)"])
print("Correlation between distance and delivery time:", correlation)

# Average delivery time, grouped by traffic density level
traffic_avg = df.groupby("Road_traffic_density")["Time_taken (min)"].mean()
print("Average delivery time by traffic density:")
print(traffic_avg)

# Average delivery time, grouped by festival status
festival_avg = df.groupby("Festival")["Time_taken (min)"].mean()
print("Average delivery time by festival status:")
print(festival_avg)

# Also worth seeing how many orders happened during festivals vs not
festival_counts = df.groupby("Festival")["Time_taken (min)"].count()
print("\nNumber of orders by festival status:")
print(festival_counts)

unknown_festival = df[df["Festival"] == "Unknown"]
print("\nFull stats for Unknown festival rows (check before trusting the mean):")
print(unknown_festival["Time_taken (min)"].describe())

# about weather conditions, we can also look at average delivery time by weather condition
print("\n--- Q4: Avg delivery time by weather condition ---")
print(df.groupby("Weather_conditions")["Time_taken (min)"].mean().sort_values(ascending=False))

#  DOES DELIVERY PERSON RATING OR AGE CORRELATE WITH SPEED?
print("\n--- Q5: Rating/age correlation with delivery time ---")
print("Rating vs time:", df["Delivery_person_Ratings"].corr(df["Time_taken (min)"]))
print("Age vs time:", df["Delivery_person_Age"].corr(df["Time_taken (min)"]))



# DOES CITY TYPE AFFECT DELIVERY TIME?


print("\n--- Q6: Avg delivery time by city type ---")
print(df.groupby("City")["Time_taken (min)"].agg(["mean", "count"]).sort_values("mean", ascending=False))


#DOES VEHICLE TYPE AFFECT DELIVERY TIME?
print("\n--- Q7: Avg delivery time by vehicle type ---")
print(df.groupby("Type_of_vehicle")["Time_taken (min)"].mean().sort_values(ascending=False))


#WHAT HOUR OF THE DAY IS SLOWEST?
print("\n--- Q8: Avg delivery time by hour of day ---")
print(df.groupby("order_hour")["Time_taken (min)"].mean().sort_values(ascending=False))


#DOES ORDER BATCHING (MULTIPLE_DELIVERIES) SLOW THINGS DOWN?
print("\n--- Q9: Avg delivery time by number of batched deliveries ---")
print(df.groupby("multiple_deliveries")["Time_taken (min)"].agg(["mean", "count"]))


# ============================================================
# DETAIL: BREAK DISTANCE INTO BUCKETS TO SEE THE SHAPE OF THE RELATIONSHIP
# ============================================================

valid_df = df[df["has_valid_distance"]].copy()

# Create distance buckets (bins)
valid_df["distance_bucket"] = pd.cut(
    valid_df["distance_km"],
    bins=[0, 5, 10, 15, 20, 25],
    labels=["0-5km", "5-10km", "10-15km", "15-20km", "20-25km"]
)

print("\n--- Avg delivery time by distance bucket ---")
print(valid_df.groupby("distance_bucket")["Time_taken (min)"].agg(["mean", "count"]))