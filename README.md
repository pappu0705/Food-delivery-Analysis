# Zomato Delivery Time Analysis

A data analysis project exploring what factors actually drive food delivery time, using a real-world Zomato dataset of 45,584 orders. Built end-to-end: data cleaning, exploratory analysis, and visualization in Python (pandas, matplotlib).

## Dataset

45,584 food delivery orders with delivery person details, restaurant/delivery GPS coordinates, weather, traffic, festival status, vehicle type, and total delivery time.

## Data Cleaning

Two real data quality bugs were found and fixed during cleaning:

1. **GPS sign-flip bug**: 431 rows had negative `Restaurant_latitude` and 162 had negative `Restaurant_longitude`. Since this dataset is India-only (all real coordinates should be positive), these were fixed with `abs()`.
2. **Mixed time formats**: `Time_Orderd` contained both normal `"HH:MM"` text and Excel decimal-fraction-of-a-day values (e.g. `0.458333` = 11:00 AM) mixed in the same column — 4,068 rows used the decimal format. A custom function detects and converts both formats into a clean `order_hour` column, with care taken to round (not truncate) to avoid off-by-one hour errors from floating-point imprecision.

Additionally, 3,640 rows had corrupted `(0,0)`-cluster coordinates that produced fake-but-plausible delivery distances (the bug doesn't show up as an extreme outlier — it blends into the normal data range). These rows were **flagged** (`has_valid_distance` column) rather than deleted, so they're excluded only from distance-based analysis but retained for every other column.

Missing values were handled per-column based on what the missingness actually meant — median for numeric fields (age, ratings), `0` for `multiple_deliveries` (missing logically means a single, unbatched order), mode for `order_hour`, and `"Unknown"` as its own category for categorical fields (weather, traffic, festival, city) rather than guessing a value.

## Key Findings

Ranked by effect size on delivery time:

| Factor | Effect | Notes |
| Order batching (0→3 deliveries) | +25 min (~109%) | Strongest single factor found |
| Festival day | +19.5 min (~75%) | 896 vs 44,460 orders, both reliable sample sizes |
| Traffic (Jam vs Low) | +10 min (~47%) | Medium and High traffic are nearly identical to each other |
| Weather (Cloudy/Fog vs Sunny) | +7 min (~32%) | Sunny consistently fastest |
| Distance (0-15km) | Strong, then flattens | See note below |
| Vehicle type | ~3 min | Minor effect |

**Distance has a ceiling effect**: bucketing distance into 5km ranges revealed delivery time climbs steadily from 0km up to ~15km, then **flattens out completely** from 15-25km. A single correlation coefficient (r=0.32) hid this — it averaged together a real, steep short-distance relationship with a flat long-distance one. Past ~15km, traffic/festivals/batching dominate over any additional distance.

**Delivery person rating correlates with speed** (r=-0.33), and age correlates with slower delivery (r=+0.29) — both are correlational, not necessarily causal.

### Caveats
- **Semi-Urban city data is unreliable**: it showed by far the highest average delivery time (49.7 min vs ~23-27 min elsewhere), but on only 164 orders out of 45,584 — too small a sample to trust without more data.
- A small "Unknown" festival-status subgroup (228 orders) showed an unusually fast, tight-clustered average (11.2 min, std 1.2) — investigated and determined to be an unrelated subgroup quirk, not a real signal about festivals.
- The distance-bucket chart uses a y-axis that doesn't start at zero, which visually exaggerates the early jump relative to the later (larger, in real terms) one.

## Project Structure 

zomato_analysis/
├── Zomato_Dataset.csv       # Raw input data
├── zomato_cleaned.csv       # Cleaned output from 01_explore_data.py
├── 01_explore_data.py       # Data exploration + cleaning
├── 02_eda.py                # Exploratory analysis (9 questions answered)
├── 03_visualize.py          # 6 charts saved as PNGs
├── chart1_traffic.png
├── chart2_festival.png
├── chart3_weather.png
├── chart4_distance.png
├── chart5_batching.png
├── chart6_hourly.png
└── README.md