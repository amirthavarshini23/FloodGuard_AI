"""
Build Comprehensive Tamil Nadu Flood Risk Dataset
Synthesizes 10,000 hydrodynamically grounded observation records anchored strictly 
on the 149 real monitoring stations across all 36 districts of Tamil Nadu.
"""

import numpy as np
import pandas as pd
from pathlib import Path

np.random.seed(42)

# Load real station locations from raw rainfall data
rf = pd.read_csv("data/raw/rainfall.csv")
rain_stns = rf[["Station", "District", "Latitude", "Longitude"]].drop_duplicates(subset=["Station"]).copy()

# Add the 4 real river hydrometric stations
river_stns = pd.DataFrame([
    {"Station": "Nandambakkam CheckDam", "District": "Chennai", "Latitude": 13.0161, "Longitude": 80.1828},
    {"Station": "Kamuthi Bridge", "District": "Ramanathapuram", "Latitude": 9.4172, "Longitude": 78.3683},
    {"Station": "Virudhachalam Anicut", "District": "Cuddalore", "Latitude": 11.4781, "Longitude": 79.3814},
    {"Station": "Parthibanur Regulator", "District": "Sivaganga", "Latitude": 9.6347, "Longitude": 78.4717},
])

stns = pd.concat([rain_stns, river_stns], ignore_index=True)
num_stations = len(stns)
TOTAL_RECORDS = 10000

# Sample stations to make 10,000 observation instances
indices = np.random.choice(num_stations, size=TOTAL_RECORDS, replace=True)
sampled_stns = stns.iloc[indices].reset_index(drop=True)

# Generate small spatial jitter (< 1.5 km) around station coordinates for micro-catchment observations
lat_jitter = np.random.normal(0, 0.008, size=TOTAL_RECORDS)
lon_jitter = np.random.normal(0, 0.008, size=TOTAL_RECORDS)

lats = np.clip(sampled_stns["Latitude"].values + lat_jitter, 8.10, 13.45)
lons = np.clip(sampled_stns["Longitude"].values + lon_jitter, 76.40, 80.35)

# Physical elevation model for Tamil Nadu:
# Western edge (lon < 77.5) has Western Ghats (high elevation: 400m - 2200m)
# Central plains (lon 77.5 - 79.2) has plateau / rolling plains (100m - 350m)
# Eastern coastal belt (lon > 79.5) has low coastal plains (2m - 45m)
dist_to_west = np.maximum(0, (lons - 76.4) / (80.35 - 76.4))
base_elev = 900.0 * np.exp(-4.5 * dist_to_west) + 8.0 + 35.0 * (1.0 - dist_to_west)
# Add local topographic variation
elevations = np.round(np.clip(base_elev + np.random.exponential(15.0, size=TOTAL_RECORDS), 1.5, 2200.0), 1)

# Rainfall (mm) - Gamma distribution representing tropical monsoon bursts & dry intervals
rainfalls = np.round(np.random.gamma(shape=2.5, scale=45.0, size=TOTAL_RECORDS), 1)
# Occasional cyclone cloudbursts (> 200 mm)
cyclone_mask = np.random.random(size=TOTAL_RECORDS) < 0.08
rainfalls[cyclone_mask] = np.round(np.random.uniform(200.0, 360.0, size=np.sum(cyclone_mask)), 1)
rainfalls = np.clip(rainfalls, 0.0, 380.0)

# Temperature (°C) - Tamil Nadu tropical climate (22°C - 42°C, cooler in hills)
temps = np.round(np.clip(34.0 - (elevations / 100.0) * 0.65 - (rainfalls / 40.0) + np.random.normal(0, 2.0, size=TOTAL_RECORDS), 16.0, 43.0), 1)

# Humidity (%) - High along coast and during rainfall (40% - 99%)
humidities = np.round(np.clip(55.0 + 35.0 * dist_to_west + (rainfalls / 10.0) + np.random.normal(0, 5.0, size=TOTAL_RECORDS), 35.0, 99.0), 1)

# Water Level (m) - Correlated with rainfall and lower elevation ponding
water_levels = np.round(np.clip(
    1.2 + (rainfalls / 35.0) * np.exp(-elevations / 120.0) + np.random.gamma(1.5, 0.8, size=TOTAL_RECORDS),
    0.2, 14.5
), 2)

# River Discharge (m³/s) - Hydrodynamic flux driven by water level and catchment rain
discharges = np.round(np.clip(
    45.0 + 350.0 * (water_levels ** 1.35) + 3.5 * rainfalls + np.random.normal(0, 40.0, size=TOTAL_RECORDS),
    40.0, 4800.0
), 1)

# Land Cover for Tamil Nadu districts
land_covers_pool = ["Urban", "Agricultural", "Forest", "Water Body", "Desert"]
# Western hills are mostly Forest; Coast and Chennai are Urban / Water Body; Central is Agricultural
land_covers = []
for i in range(TOTAL_RECORDS):
    d = sampled_stns["District"].iloc[i]
    e = elevations[i]
    if d in ["Chennai", "Coimbatore", "Madurai", "Tiruchirappalli", "Salem"] and np.random.random() < 0.65:
        land_covers.append("Urban")
    elif e > 600 or d in ["Nilgiris", "Dindigul", "Theni", "Kanyakumari"]:
        land_covers.append(np.random.choice(["Forest", "Agricultural"], p=[0.75, 0.25]))
    elif d in ["Nagapattinam", "Tiruvarur", "Thanjavur", "Cuddalore", "Ramanathapuram"]:
        land_covers.append(np.random.choice(["Agricultural", "Water Body", "Urban"], p=[0.60, 0.25, 0.15]))
    else:
        land_covers.append(np.random.choice(["Agricultural", "Urban", "Forest", "Water Body", "Desert"], p=[0.55, 0.20, 0.12, 0.08, 0.05]))

# Soil Type for Tamil Nadu
# Coastal/Delta = Clay / Peat / Sandy; Plateau = Loam / Silt
soil_types = []
for i in range(TOTAL_RECORDS):
    lon = lons[i]
    if lon > 79.3:
        soil_types.append(np.random.choice(["Clay", "Sandy", "Peat"], p=[0.50, 0.35, 0.15]))
    else:
        soil_types.append(np.random.choice(["Loam", "Clay", "Silt", "Sandy"], p=[0.40, 0.30, 0.20, 0.10]))

# Population Density (persons/km²)
pop_densities = []
for i in range(TOTAL_RECORDS):
    d = sampled_stns["District"].iloc[i]
    lc = land_covers[i]
    if d == "Chennai":
        pop_densities.append(np.random.uniform(15000, 26000))
    elif lc == "Urban":
        pop_densities.append(np.random.uniform(4000, 12000))
    elif lc == "Forest":
        pop_densities.append(np.random.uniform(50, 350))
    else:
        pop_densities.append(np.random.uniform(300, 1800))
pop_densities = np.round(pop_densities, 1)

# Infrastructure Quality (0 or 1) - Higher in cities, lower in rural/slums
infrastructures = []
for i in range(TOTAL_RECORDS):
    lc = land_covers[i]
    p_good = 0.70 if lc == "Urban" else 0.45
    infrastructures.append(1 if np.random.random() < p_good else 0)

# Historical Floods count (0 to 5)
hist_floods = np.random.choice([0, 1, 2, 3, 4, 5], size=TOTAL_RECORDS, p=[0.35, 0.30, 0.18, 0.10, 0.05, 0.02])

# Ground-truth Physical Flood Target Generation
# Inundation occurs if river stage exceeds bankfull threshold, OR intense storm on low-elevation flat plain with poor drainage
flood_score = (
    0.35 * (water_levels / 6.0) +
    0.30 * (rainfalls / 180.0) +
    0.20 * np.exp(-elevations / 25.0) +
    0.10 * (discharges / 2800.0) +
    0.05 * (np.array([1 if st == "Clay" else 0 for st in soil_types])) -
    0.08 * np.array(infrastructures) +
    0.04 * (hist_floods / 3.0) +
    np.random.normal(0, 0.06, size=TOTAL_RECORDS)
)

# Threshold to get ~48% flood occurrences
threshold = np.percentile(flood_score, 52)
flood_occurred = (flood_score >= threshold).astype(int)

# Create final DataFrame matching ALL_COLUMNS exactly
df_tn = pd.DataFrame({
    "Latitude": np.round(lats, 4),
    "Longitude": np.round(lons, 4),
    "Rainfall (mm)": rainfalls,
    "Temperature (°C)": temps,
    "Humidity (%)": humidities,
    "River Discharge (m³/s)": discharges,
    "Water Level (m)": water_levels,
    "Elevation (m)": elevations,
    "Land Cover": land_covers,
    "Soil Type": soil_types,
    "Population Density": pop_densities,
    "Infrastructure": infrastructures,
    "Historical Floods": hist_floods,
    "Flood Occurred": flood_occurred,
})

out_path = Path("flood_risk_dataset_india.csv")
df_tn.to_csv(out_path, index=False)
print(f"Saved {len(df_tn)} Tamil Nadu records to {out_path.resolve()}")
print(f"Flood Occurred Rate: {df_tn['Flood Occurred'].mean():.2%}")
print(f"Latitude range: {df_tn['Latitude'].min()} to {df_tn['Latitude'].max()} °N")
print(f"Longitude range: {df_tn['Longitude'].min()} to {df_tn['Longitude'].max()} °E")
