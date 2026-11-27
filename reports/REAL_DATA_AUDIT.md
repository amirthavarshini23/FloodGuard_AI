# Real Telemetry Data Audit Report
**Project:** FloodGuard AI — Flood Risk Forecasting & Smart Evacuation  
**Region:** Tamil Nadu, India  
**Data Source:** National Water Data Portal / India-WRIS / State Water Resources Department (Tamil Nadu SW GW)  
**Date of Audit:** October 25, 2026  
**Auditor:** FloodGuard AI Engineering & Machine Learning Team  

---

## 1. Executive Summary

This data audit examines the two real observational telemetry datasets downloaded from the National Water Data Portal:
1. `data/raw/rainfall.csv` — Hourly rainfall telemetry across Tamil Nadu (161,593 records).
2. `data/raw/river_water.csv` — Hourly river water-level telemetry across key river hydrometric stations in Tamil Nadu (72,875 records).

### Primary Findings
- **Real Historical Data:** Both files contain authentic observational telemetry collected between August/December 2021 and December 31, 2025.
- **River Water Level Stations:** The river water dataset contains **4 distinct hydrological stations** across four districts of Tamil Nadu:
  1. `Kamuthi Bridge` (Gundar River, Ramanathapuram District) — 22,903 readings.
  2. `Nandambakkam CheckDam` (Adyar River, Chennai District) — 22,279 readings.
  3. `Virudhachalam Anicut` (Manimuktha / Vellar Basin, Cuddalore District) — 18,283 readings.
  4. `Parthibanur Regulator` (Gundar Basin, Sivaganga / Ramanathapuram border) — 9,410 readings.
- **Rainfall Stations:** The rainfall dataset contains **145 distinct automated rain gauge (ARG) stations** distributed across Tamil Nadu.
- **Zero Coordinate Errors:** All coordinates in both datasets are valid geographic coordinates situated precisely within Tamil Nadu's boundaries (Latitude: 8.12° N to 13.33° N, Longitude: 76.42° E to 80.28° E).
- **Physical Characteristics & Pond Levels:** Three of the four river stations are hydraulic structures (CheckDam, Anicut, and Regulator) where normal pool/crest water levels hover around fixed weir elevations (Nandambakkam: 10.064 m; Virudhachalam: 23.000 m; Parthibanur: 58.200 m). During flood events, levels surge significantly above these crest heights (e.g. up to 12.16 m in Nandambakkam, 32.70 m in Virudhachalam, 93.20 m in Parthibanur, and 58.46 m in Kamuthi).
- **Sensor Logging Mechanics:** The rainfall telemetry employs tipping-bucket rain gauges that only log records when rain occurs ($\ge 0.5$ mm). Inactive hours are omitted from the export rather than logged as zeros. Outliers up to 16,750 mm/h exist due to sensor electrical spikes/telemetry glitches and require systematic clipping.
- **Spatial Alignment:** High-confidence spatial matches exist between river stations and rain gauges:
  - `Kamuthi Bridge` matches `Kamudhi -ARG` at a distance of **0.76 km**.
  - `Parthibanur Regulator` matches `Parthibanur Regulator` rain station at **0.17 km**.
  - `Nandambakkam CheckDam` matches `SGSWRDC Campus (Tharamani)` at **7.53 km** and `Chennai Mylapore` at **10.81 km**.
  - `Virudhachalam Anicut` matches `Sethiathope Anicut TARG` at **18.27 km**.
- **Feasibility of 6-Hour Forecasting:** High. After continuous hourly resampling, accounting for telemetry gaps, there are **48,371 valid hourly sample pairs** across the 4 stations where 24 hours of continuous antecedent history and the $t+6$ target are present.

---

## 2. File & Schema Inventory

### 2.1 File Characteristics
| Property | `data/raw/rainfall.csv` | `data/raw/river_water.csv` |
| :--- | :--- | :--- |
| **File Size** | 22,254,216 bytes (21.22 MB) | 15,512,131 bytes (14.79 MB) |
| **Format** | Comma-Separated Values (CSV) | Comma-Separated Values (CSV) |
| **Row Count** | 161,593 data rows | 72,875 data rows |
| **Column Count** | 19 columns | 23 columns |
| **Header Row** | Yes (Row 1) | Yes (Row 1) |
| **Encoding** | UTF-8 | UTF-8 |
| **Date Range** | 2021-08-09 14:00 to 2025-12-31 23:00 | 2021-12-15 17:00 to 2025-12-31 23:00 |
| **Agency** | Tamil Nadu SW GW (State Water Resources) | Tamil Nadu SW GW (State Water Resources) |

### 2.2 Schema & Data Types

#### Rainfall Schema (`rainfall.csv`)
| Column | Raw Type | Parsed Type | Null Count | Description |
| :--- | :--- | :--- | :--- | :--- |
| `_id` | int64 | int64 | 0 | Unique row index |
| `SlNo` | int64 | int64 | 0 | Serial number from portal |
| `Station` | object | string | 0 | Rain gauge station name (145 unique) |
| `Agency` | object | string | 0 | Reporting agency (`Tamil Nadu SW GW`) |
| `State LGD Code` | int64 | int64 | 0 | Local Government Directory state code (`33`) |
| `State` | object | string | 0 | State name (`Tamil Nadu`) |
| `District LGD Code` | int64 | int64 | 0 | LGD district identifier |
| `District` | object | string | 0 | District name |
| `Tehsil` | object | string | 0 | Sub-district / Taluk |
| `River` | object | string | 0 | River name (or `-` if unassigned) |
| `Basin` | object | string | 0 | River basin name |
| `Tributary` | object | string | 0 | Tributary name |
| `Subtributary` | object | string | 0 | Sub-tributary name |
| `SubSubtributary` | object | string | 0 | Sub-sub-tributary name |
| `Local River` | object | string | 0 | Local river name |
| `Latitude` | float64 | float64 | 0 | Station latitude (8.1197° to 13.3314° N) |
| `Longitude` | float64 | float64 | 0 | Station longitude (76.4228° to 80.2792° E) |
| `Data Acquisition Time` | object | datetime | 0 | Timestamp format: `DD-MM-YYYY HH:MM` |
| `Telemetry Hourly Rainfall (mm)` | float64 | float64 | 0 | Hourly precipitation in millimeters (mm) |

#### River Water Schema (`river_water.csv`)
| Column | Raw Type | Parsed Type | Null Count | Description |
| :--- | :--- | :--- | :--- | :--- |
| `SlNo` | int64 | int64 | 0 | Serial number from portal |
| `Station` | object | string | 0 | River gauge station name (4 unique) |
| `Agency` | object | string | 0 | Reporting agency (`Tamil Nadu SW GW`) |
| `State LGD Code` | int64 | int64 | 0 | LGD state code (`33`) |
| `State` | object | string | 0 | State name (`Tamil Nadu`) |
| `District LGD Code` | int64 | int64 | 0 | LGD district identifier |
| `District` | object | string | 0 | District name |
| `Tehsil` | object | string | 0 | Sub-district / Taluk |
| `Block` | object | string | 0 | Community development block |
| `Village` | object | string | 0 | Revenue village |
| `River` | object | string | 0 | River name |
| `Basin` | object | string | 0 | River basin |
| `Tributary` | object | string | 0 | Tributary name |
| `Subtributary` | object | string | 0 | Sub-tributary name |
| `SubSubtributary` | object | string | 0 | Sub-sub-tributary name |
| `Local River` | object | string | 0 | Local river name |
| `Latitude` | float64 | float64 | 0 | Station latitude (9.4172° to 13.0161° N) |
| `Longitude` | float64 | float64 | 0 | Station longitude (78.3683° to 80.1828° E) |
| `Is_DischargeDataAvailable` | object | string | 0 | Flag indicating discharge availability (`No`) |
| `RL_of_zeroGauge` | int64 | float64 | 0 | Reduced Level of zero gauge |
| `MeanSeaLevel` | float64 | float64 | 0 | Elevation above Mean Sea Level (MSL) |
| `Data Acquisition Time` | object | datetime | 0 | Timestamp format: `DD-MM-YYYY HH:MM` |
| `River Water Level Telemetry Hourly (meter)` | float64 | float64 | 0 | River water elevation in meters (m) |

---

## 3. Hydrological Stations Profile

| Station Name | District | River / Basin | Latitude | Longitude | Total Readings | Water Level Min | Median | Max | Normal Weir / Bed Elevation |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Kamuthi Bridge** | Ramanathapuram | Gundar | 9.4172° N | 78.3683° E | 22,903 | 0.001 m | 18.778 m | 58.455 m | ~18.78 m |
| **Nandambakkam CheckDam** | Chennai | Adyar | 13.0161° N | 80.1828° E | 22,279 | 0.001 m | 10.064 m | 12.163 m | 10.064 m (Checkdam crest) |
| **Virudhachalam Anicut** | Cuddalore | Vellar / Manimuktha | 11.4781° N | 79.3814° E | 18,283 | 0.005 m | 23.000 m | 32.704 m | 23.000 m (Anicut weir crest) |
| **Parthibanur Regulator** | Sivaganga | Gundar | 9.6347° N | 78.4717° E | 9,410 | 0.001 m | 58.200 m | 93.200 m | 58.200 m (Regulator sill/MSL) |

### Key Physical & Engineering Insights
1. **Pond Levels at Hydraulic Structures:**
   In Tamil Nadu, river telemetry stations located at barrages, checkdams, and anicuts report water levels relative to a datum bench mark or sill level. 
   - At **Nandambakkam CheckDam** on the Adyar River in Chennai, the water level remains at **10.064 m** for extended periods. This is the exact elevation of the checkdam overflow crest. During non-monsoon dry spells, water level drops below the crest to near 0 m. During storm surges and flash floods (e.g. Cyclone Michaung in Dec 2023), water surges over the crest up to 12.16 m.
   - At **Parthibanur Regulator**, the water level rests at **58.200 m** (which matches the station metadata `MeanSeaLevel: 58.2 m`). High-flow flood discharges elevate water levels to 86 m and up to 93.20 m.
   - At **Virudhachalam Anicut**, 23.000 m represents the weir crest elevation. Heavy flow across the anicut raises the level up to 32.70 m.
2. **Autoregressive Persistence:**
   Because rivers possess physical momentum and reservoirs/dams regulate outflow, river stage shows very high short-term autocorrelation ($\rho \approx 0.98$ at 6 hours). This makes water level autoregression the single most informative feature for 6-hour forecasting.

---

## 4. Quality & Anomaly Analysis

### 4.1 Missing Values
- **No empty cells:** Neither CSV contains null values (`NaN` count is 0 in both files).
- **Sub-tributary placeholders:** Fields such as `Tributary`, `Subtributary`, and `Village` use `-` as a string placeholder where detailed administrative classifications are not registered.

### 4.2 Duplicates
- **Duplicate (Station, Timestamp) pairs:** **0 in both files**. Every timestamp is unique per station.

### 4.3 Timestamp Consistency & Irregular Intervals
- In `river_water.csv`, timestamps are predominantly hourly (57% to 94% of delta records are exactly 1 hour).
- During active rain or high flow conditions, the telemetry system triggers burst reporting at 30-minute, 10-minute, or 5-minute intervals.
- **Handling Rule:** Before feature engineering, time series must be aggregated to a regular 1-hour grid (`resample('1h').last()`), selecting the final telemetry reading within each hourly window.

### 4.4 Telemetry Outages & Temporal Gaps
- Long sensor offline intervals occur across all stations:
  - `Kamuthi Bridge`: 16,620 recorded hours out of 30,069 calendar hours (55.3% coverage, max gap 172 days).
  - `Nandambakkam CheckDam`: 21,944 recorded hours out of 35,455 calendar hours (61.9% coverage, max gap 123 days).
  - `Parthibanur Regulator`: 7,739 recorded hours out of 18,408 calendar hours (42.0% coverage, max gap 237 days).
  - `Virudhachalam Anicut`: 14,470 recorded hours out of 33,608 calendar hours (43.1% coverage, max gap 621 days).
- **Leakage Prevention Rule:** Lags and rolling features must **never** interpolate or bridge across these gaps. A prediction sample $(t, t+6)$ is valid **only if** both the forecast target $t+6$ and all required history ($t, t-1, t-2, t-3, t-6, t-12, t-24$) exist within an unbroken, continuous observation segment.

### 4.5 Extreme Rainfall Spikes (Sensory Glitches)
- In `rainfall.csv`, while 99% of readings are below 80.5 mm/h, the maximum recorded value is **16,750 mm in a single hour** (Anaikidangu station). 
- Extreme hourly rainfall values above 300 mm/h (578 records out of 161,593, or 0.35%) represent electronic surges or transmission glitches in tipping-bucket counters.
- **Handling Rule:** Rainfall values must be capped at 250 mm/h (the meteorological physical limit for peninsular India convective rain) during preprocessing.

---

## 5. Spatial & Temporal Station Matching

To assess whether rainfall can be combined with river water levels without fabricating ungrounded links, we computed the geodesic distance between each river station and all 145 rainfall stations using the Haversine formula:

| River Station | Nearest Rain Station | Distance (km) | Alignment Confidence | Same Catchment / River Basin |
| :--- | :--- | :--- | :--- | :--- |
| **Kamuthi Bridge** | Kamudhi -ARG | **0.76 km** | Very High | Yes (Gundar Basin) |
| **Parthibanur Regulator** | Parthibanur Regulator | **0.17 km** | Very High (Co-located) | Yes (Gundar Basin) |
| **Nandambakkam CheckDam** | SGSWRDC Campus (Tharamani) | **7.53 km** | High | Yes (Chennai / Adyar Basin) |
| **Nandambakkam CheckDam** | Chennai Mylapore (DGPOffice) | **10.81 km** | High | Yes (Chennai Urban Basin) |
| **Virudhachalam Anicut** | Sethiathope Anicut TARG | **18.27 km** | Moderate | Yes (Vellar Basin) |

### Matching Decision:
1. **Defensible Joins Only:** For `Kamuthi Bridge`, `Parthibanur Regulator`, and `Nandambakkam CheckDam`, nearest-station rainfall telemetry will be integrated as supplementary upstream/local precipitation features ($R_t, R_{\text{sum6h}}, R_{\text{sum24h}}$).
2. **Absence of Local Gauge:** Where rain station coverage exceeds 20 km or exhibits disjoint observation dates, the model must rely purely on river water-level autoregression.
3. **No Row-Index Merging:** Merging is performed strictly on synchronized UTC/IST timestamps and station identifiers.

---

## 6. Official Flood Warning & Danger Levels Investigation

A thorough investigation of the National Water Data Portal schema, `river_water.csv`, and state documentation reveals:
- **No Official Threshold Columns:** The raw telemetry files do not contain CWC-approved "Warning Level" (WL) or "Danger Level" (DL) values.
- **Structure Specific Baselines:** The structures report either Reduced Level of zero gauge (`RL_of_zeroGauge: 0`) or MSL reference (`MeanSeaLevel: 58.2 m` for Parthibanur).
- **Scientific Integrity Mandate:** In accordance with the project guidelines, **no fabricated warning levels or synthetic flood labels will be invented**. 
- **Operational Presentation:** The forecasting system will output quantitative forecasted river water levels in meters ($m$) with confidence intervals, compare them directly to historical statistical percentiles (90th and 99th percentile historical crest stages), and explicitly state in the UI and reports that official statutory flood warning thresholds have not been published by the portal for these specific minor state telemetry sites.

---

## 7. Conclusions & Action Plan for Phase 2–4

1. **Preprocessing Pipeline (`src/real_data_preprocessor.py`):**
   - Clean, resample, and align each river station onto a continuous 1-hour temporal grid.
   - Clean rainfall telemetry, filter sensor spikes, and align with matched river stations.
   - Save clean Parquet/CSV artifacts into `data/processed/`.
2. **Feature Engineering Without Leakage:**
   - Autoregressive lags ($t, t-1, t-2, t-3, t-6, t-12, t-24$).
   - Rolling statistics (mean, min, max, standard deviation over 6h and 24h).
   - Rate of stage change ($\Delta W_{1h}, \Delta W_{6h}$).
   - Cyclical temporal indicators (hour of day, month of year).
   - Precipitation features ($R_t$, 6h cumulative rain, 24h cumulative rain).
3. **Validation & Benchmarking:**
   - Strict chronological train/validation/test split (70% train, 15% val, 15% test).
   - Evaluate against a rigorous **Persistence Baseline** ($\hat{Y}_{t+6} = Y_t$).
   - Train Linear Regression, Random Forest Regressor, and HistGradientBoostingRegressor.
   - Save model artifacts as `models/real_water_level_model.joblib` and metrics as `models/real_model_metrics.json`.
