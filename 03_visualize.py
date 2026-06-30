import pandas as pd
import matplotlib.pyplot as plt

# ============================================================
# SETUP
# ============================================================

df = pd.read_csv("zomato_cleaned.csv")
plt.rcParams["figure.dpi"] = 100
plt.rcParams["font.size"] = 10
COLOR = "#E23744"  # Zomato's brand red, just for a nice consistent look


# ============================================================
# CHART 1: TRAFFIC DENSITY vs DELIVERY TIME
# ============================================================

traffic_avg = df.groupby("Road_traffic_density")["Time_taken (min)"].mean()
# Put the categories in a logical order instead of alphabetical
traffic_order = ["Low", "Medium", "High", "Jam", "Unknown"]
traffic_avg = traffic_avg.reindex(traffic_order)

plt.figure(figsize=(6, 4))
plt.bar(traffic_avg.index, traffic_avg.values, color=COLOR)
plt.title("Avg Delivery Time by Traffic Density")
plt.xlabel("Traffic Density")
plt.ylabel("Avg Time (min)")
plt.tight_layout()
plt.savefig("chart1_traffic.png")
plt.close()  # closes this figure so it doesn't bleed into the next chart


# ============================================================
# CHART 2: FESTIVAL vs DELIVERY TIME
# ============================================================
# Excluding "Unknown" here -- we already determined that group
# isn't meaningfully about festivals, it's a separate oddity.

festival_data = df[df["Festival"].isin(["Yes", "No"])]
festival_avg = festival_data.groupby("Festival")["Time_taken (min)"].mean()

plt.figure(figsize=(5, 4))
plt.bar(festival_avg.index, festival_avg.values, color=COLOR)
plt.title("Avg Delivery Time: Festival vs Normal Day")
plt.xlabel("Festival Day?")
plt.ylabel("Avg Time (min)")
plt.tight_layout()
plt.savefig("chart2_festival.png")
plt.close()


# ============================================================
# CHART 3: WEATHER vs DELIVERY TIME
# ============================================================

weather_data = df[df["Weather_conditions"] != "Unknown"]
weather_avg = weather_data.groupby("Weather_conditions")["Time_taken (min)"].mean().sort_values()

plt.figure(figsize=(7, 4))
plt.barh(weather_avg.index, weather_avg.values, color=COLOR)  # barh = horizontal bars, reads easier with text labels
plt.title("Avg Delivery Time by Weather Condition")
plt.xlabel("Avg Time (min)")
plt.tight_layout()
plt.savefig("chart3_weather.png")
plt.close()


# ============================================================
# CHART 4: DISTANCE BUCKETS vs DELIVERY TIME
# ============================================================
# Using the same bucketing approach we used in the EDA file to
# uncover the "flattens out after 10-15km" pattern.

valid_df = df[df["has_valid_distance"]].copy()
valid_df["distance_bucket"] = pd.cut(
    valid_df["distance_km"],
    bins=[0, 5, 10, 15, 20, 25],
    labels=["0-5km", "5-10km", "10-15km", "15-20km", "20-25km"]
)
distance_avg = valid_df.groupby("distance_bucket")["Time_taken (min)"].mean()

plt.figure(figsize=(7, 4))
plt.plot(distance_avg.index, distance_avg.values, marker="o", color=COLOR, linewidth=2)
plt.title("Avg Delivery Time by Distance Bucket")
plt.xlabel("Distance")
plt.ylabel("Avg Time (min)")
plt.tight_layout()
plt.savefig("chart4_distance.png")
plt.close()


# ============================================================
# CHART 5: BATCHED DELIVERIES vs DELIVERY TIME
# ============================================================

batch_avg = df.groupby("multiple_deliveries")["Time_taken (min)"].mean()

plt.figure(figsize=(6, 4))
plt.bar(batch_avg.index.astype(str), batch_avg.values, color=COLOR)
plt.title("Avg Delivery Time by Number of Batched Orders")
plt.xlabel("Multiple Deliveries (count)")
plt.ylabel("Avg Time (min)")
plt.tight_layout()
plt.savefig("chart5_batching.png")
plt.close()


# ============================================================
# CHART 6: HOUR OF DAY vs DELIVERY TIME
# ============================================================

hourly_avg = df.groupby("order_hour")["Time_taken (min)"].mean().sort_index()

plt.figure(figsize=(8, 4))
plt.plot(hourly_avg.index, hourly_avg.values, marker="o", color=COLOR,
         linewidth=0)  # linewidth=0 removes the connecting line, keeps just the dots
plt.title("Avg Delivery Time by Hour of Day\n(No orders recorded for hours 1-7)")
plt.xlabel("Hour (24h)")
plt.ylabel("Avg Time (min)")
plt.xticks(range(0, 24, 2))
plt.tight_layout()
plt.savefig("chart6_hourly.png")
plt.close()

print("All 6 charts saved as PNG files in this folder.")