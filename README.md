# 🌊 FloodGuard AI
### ML-Based Flood Risk Forecasting, Real Hydrometric Telemetry & Evacuation Optimization

> **"Predict Risk. Plan Smarter. Protect Lives."**

FloodGuard AI is an integrated disaster intelligence and environmental decision-support platform. It unites two complementary pipelines:
1. **Real Observational Hydrometric Telemetry & 6-Hour River Stage Forecasting:** Trained on authentic hourly rainfall and river stage observations from the **National Water Data Portal (NWIC / India-WRIS)** and Tamil Nadu State Water Resources Department (SW GW).
2. **National Macro-Risk Classification & Evacuation Routing:** Trained on a 10,000-station pan-India environmental benchmark, featuring risk-aware NetworkX A* evacuation routing around inundated corridors.

The system is deployed with a high-performance **FastAPI backend** (serving both pipelines) and an interactive **React 19 + TypeScript + Tailwind CSS** frontend styled with a distinctive seaside-inspired color palette, alongside a legacy Streamlit interface.

---

## 📑 Table of Contents
1. [System Architecture & Pipelines](#system-architecture--pipelines)
2. [Real Observational Telemetry Pipeline (Tamil Nadu)](#real-observational-telemetry-pipeline-tamil-nadu)
3. [Synthetic National Benchmark & Evacuation Routing](#synthetic-national-benchmark--evacuation-routing)
4. [FastAPI Backend & API Endpoints](#fastapi-backend--api-endpoints)
5. [React 19 Frontend Application](#react-19-frontend-application)
6. [Installation & Execution Commands](#installation--execution-commands)
7. [Automated Verification & Test Suites](#automated-verification--test-suites)
8. [Comprehensive Folder Structure](#comprehensive-folder-structure)
9. [Operational Limitations & Ethical Disclosure](#operational-limitations--ethical-disclosure)

---

## 🏛️ System Architecture & Pipelines

```mermaid
flowchart TD
    subgraph Data Tier
        RAW_RAIN["data/raw/rainfall.csv\n(161,593 records, 145 ARGs)"]
        RAW_RIVER["data/raw/river_water.csv\n(72,875 records, 4 stations)"]
        SYN_DATA["flood_risk_dataset_india.csv\n(10,000 India records)"]
    end

    subgraph Preprocessing & Feature Engineering
        PREPROC["src/real_data_preprocessor.py\nHourly Resampling, Glitch Filter,\nSpatial Haversine Joins & Lags"]
        PROC_OUT["data/processed/\ncleaned_station_features.parquet\n(40,591 continuous records)"]
    end

    subgraph Modeling & Artifacts
        TRAINER_REAL["src/real_model_trainer.py\nChronological Splits, Baseline Benchmarking"]
        ART_REAL["models/real_water_level_model.joblib\nmodels/real_model_metrics.json"]
        TRAINER_SYN["src/model_trainer.py\nRandom Forest & Baselines"]
        ART_SYN["models/flood_model.joblib\nmodels/model_metrics.json"]
    end

    subgraph Backend Services
        FASTAPI["backend/main.py (FastAPI, Port 8000)"]
        SVC_REAL["backend/services/real_forecast_service.py"]
        SVC_SYN["backend/services/ml_service.py"]
        SVC_ROUTE["backend/services/routing_service.py (NetworkX)"]
    end

    subgraph Presentation Tier
        REACT["frontend/ (React 19 + Vite + Tailwind CSS, Port 5173)"]
        STREAMLIT["app.py (Streamlit Legacy, Port 8501)"]
    end

    RAW_RAIN --> PREPROC
    RAW_RIVER --> PREPROC
    PREPROC --> PROC_OUT
    PROC_OUT --> TRAINER_REAL --> ART_REAL --> SVC_REAL --> FASTAPI
    SYN_DATA --> TRAINER_SYN --> ART_SYN --> SVC_SYN --> FASTAPI
    FASTAPI --> REACT
    FASTAPI --> STREAMLIT
```

---

## 🌊 Real Observational Telemetry Pipeline (Tamil Nadu)

### 1. Data Source & Ingestion
- **Source:** National Water Data Portal / India-WRIS / State Water Resources Department (`Tamil Nadu SW GW`).
- **Rainfall File:** `data/raw/rainfall.csv` (21.22 MB, 161,593 records, 145 Automated Rain Gauge stations).
- **River Water Level File:** `data/raw/river_water.csv` (14.79 MB, 72,875 records, 4 hydrometric river stations).
- **Temporal Span:** August 2021 to December 31, 2025.
- **Geographic Bounds:** Latitude 8.12° N to 13.33° N, Longitude 76.42° E to 80.28° E (strictly within Tamil Nadu).

### 2. Hydrometric Stations Monitored
| Station Name | District | River / Basin | Coords (Lat, Lon) | Total Rows | Valid 6h Samples | Nearest Rain Gauge | Distance |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Kamuthi Bridge** | Ramanathapuram | Gundar | 9.4172°N, 78.3683°E | 22,903 | 11,948 | Kamudhi -ARG | **0.76 km** |
| **Nandambakkam CheckDam** | Chennai | Adyar | 13.0161°N, 80.1828°E | 22,279 | 14,196 | SGSWRDC Campus (Tharamani) | **7.53 km** |
| **Virudhachalam Anicut** | Cuddalore | Vellar / Manimuktha | 11.4781°N, 79.3814°E | 18,283 | 9,946 | Sethiathope Anicut TARG | **18.27 km** |
| **Parthibanur Regulator** | Sivaganga | Gundar | 9.6347°N, 78.4717°E | 9,410 | 4,501 | Parthibanur Regulator | **0.17 km** |

### 3. Preprocessing, Resampling & Spatial Matching
- **Hourly Resampling:** Irregular burst reporting (5m/30m) is aggregated to a regular 1-hour grid (`resample('1h').last()`), preserving true sensor downtime gaps as `NaN`.
- **Telemetry Spike Filtering:** Physical limits are enforced: sensor glitches $> 250$ mm/h in tipping-bucket counters are clipped to 250 mm/h.
- **Spatial Alignment:** Geodesic Haversine formula identifies nearest automated rain gauges within the same catchment basin.
- **Leakage Prevention:** Features are computed strictly using data available up to forecast time $t$. Telemetry outages are not bridged; a sample is eligible only if 24 hours of prior history and the $t+6$ target are present.
- **Preprocessing Command:**
  ```powershell
  python src/real_data_preprocessor.py
  ```

### 4. Machine Learning Benchmarks (Out-of-Sample Test Sets)
Split chronologically per station: 70% Train, 15% Validation, 15% Test (6,092 test observations).

| Station | Persistence MAE | Persistence RMSE | Optimal Model Name | Optimal Test MAE | Optimal Test RMSE | RMSE Improvement |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Kamuthi Bridge** | 1.1957 m | 4.2931 m | **HistGradientBoosting** | **0.7684 m** | **3.2715 m** | **+23.80% (MAE: +35.74%)** |
| **Nandambakkam CheckDam** | 0.0442 m | 0.4781 m | **Ridge Regression** | 0.0926 m | **0.4220 m** | **+11.74%** |
| **Parthibanur Regulator** | 0.0585 m | 0.3698 m | **Ridge Regression** | 0.1171 m | **0.2882 m** | **+22.07%** |
| **Virudhachalam Anicut** | 0.0298 m | 0.1456 m | **Persistence Baseline** | **0.0298 m** | **0.1456 m** | Baseline Optimal (Weir Holding) |
| **Pooled Cross-Basin (6,092 obs)** | 0.3812 m | 2.3505 m | **Ridge Regression (Station Intercepts)** | 0.5503 m | **1.8514 m** | **+21.24% ($R^2$: 0.9939)** |

- **Training Command:**
  ```powershell
  python src/real_model_trainer.py
  ```
- **Evaluation Report:** Detailed findings are documented in [`reports/REAL_MODEL_EVALUATION.md`](file:///d:/Projects/Flood_risk_prediction/reports/REAL_MODEL_EVALUATION.md).

---

## 📊 Synthetic National Benchmark & Evacuation Routing

- **Dataset:** `flood_risk_dataset_india.csv` (10,000 records, 14 features, zero nulls).
- **Target:** `Flood Occurred` (Binary classification: 50.57% positive / 49.43% negative).
- **Core Model:** Scikit-Learn `RandomForestClassifier` (200 trees, balanced weights) encapsulated in a `Pipeline` with `ColumnTransformer` (Median/Mode imputation, `StandardScaler`, and `OneHotEncoder`).
- **Evacuation Engine (`src/route_optimizer.py`):** NetworkX road network graph routing. Formulates a convex normalized cost function:
  $$\text{Cost}(e) = (1 - \lambda)\frac{d_e}{d_{\max}} + \lambda (H_e)^\gamma$$
  Solving via Dijkstra and A* search with an admissible great-circle Haversine heuristic.

---

## ⚡ FastAPI Backend & API Endpoints

The backend is written in FastAPI (`backend/main.py`) running on `http://127.0.0.1:8000`:

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/health` | Health status of datasets, ML pipelines, and routing engine |
| `GET` | `/api/real-forecast/stations` | List all 4 Tamil Nadu telemetry stations with coordinates and metadata |
| `GET` | `/api/real-forecast/history` | Historical hourly telemetry stage and rainfall (`?station=...&hours=...`) |
| `GET` | `/api/real-forecast/predict` | 6-hour ahead water-level forecast with persistence baseline comparison |
| `GET` | `/api/real-forecast/metrics` | Station-by-station and pooled ML benchmark metrics |
| `POST` | `/api/predict` | Single-point flood risk prediction for synthetic benchmark |
| `POST` | `/api/simulate/scenario` | What-if crisis scenario delta simulation |
| `GET` | `/api/map/observations` | Geospatial points with pagination and spatial filtering |
| `POST` | `/api/routes/optimize` | NetworkX shortest vs. flood-resilient evacuation route computation |
| `GET` | `/api/incidents` | Active emergency incidents and dispatch directives |

---

## 🎨 React 19 Frontend Application

Located in `frontend/`:
- **Stack:** React 19, TypeScript, Vite, Tailwind CSS v4, React Router, Recharts, Lucide React.
- **Theme:** Seaside Light Palette:
  - Ocean Blue: `#26648E`
  - Sky Blue: `#4F8FC0`
  - Sea Turquoise: `#53D2DC`
  - Soft Sand: `#FFE3B3`
  - Canvas: `#F7FAFC`, Border: `#E3EAF0`
- **Navigation Pages:**
  1. `/dashboard` — Command Center & Macro KPI Overview
  2. `/predict` — Risk Prediction Lab & Crisis Presets
  3. `/telemetry` — **Tamil Nadu River Water-Level Telemetry & 6h Hydrograph Forecasting**
  4. `/map` — Interactive Risk Map
  5. `/evacuation` — Evacuation Route Studio (NetworkX routing)
  6. `/simulator` — What-If Sensitivity Simulator
  7. `/incidents` — Incident Center & Dispatch Triage
  8. `/data` — Dataset Explorer & EDA
  9. `/models` — Model Benchmarks & Explainability
  10. `/methodology` — Methodology & Architectural Documentation

---

## 💻 Installation & Execution Commands

### Prerequisites
- Python 3.10+ (tested on Python 3.13)
- Node.js 18+ and npm
- Windows PowerShell

### Step 1: Install Python Dependencies
```powershell
pip install -r requirements.txt
```

### Step 2: Run Real Telemetry Preprocessing & Model Training
```powershell
# 1. Preprocess telemetry and match rain-river stations
python src/real_data_preprocessor.py

# 2. Train and evaluate 6-hour forecasting models against persistence baseline
python src/real_model_trainer.py
```

### Step 3: Run the Completed Application

#### Option A: Full Stack (React + FastAPI Backend) — Recommended
In Terminal 1 (Start FastAPI Backend):
```powershell
uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload
```

In Terminal 2 (Start React Frontend):
```powershell
cd frontend
npm install
npm run dev
```
Open your browser at `http://localhost:5173`.

#### Option B: Streamlit Application (Legacy Demo)
```powershell
streamlit run app.py
```
Open your browser at `http://localhost:8501`.

---

## 🧪 Automated Verification & Test Suites

The project contains two comprehensive test suites with 100% pass rates:

### 1. Real Telemetry Forecasting Test Suite
Tests file discovery, schema validation, sensor spike clipping, spatial station matching, leakage prevention, persistence baseline, model artifacts, and FastAPI endpoints.
```powershell
pytest tests/test_real_forecasting.py -v
```
*Result: 8 passed, 0 errors in 14.34s.*

### 2. Core Components Test Suite
Tests data loading, preprocessing pipelines, model inference, metric consistency, FastAPI prediction endpoints, graph routing, and map engine.
```powershell
python tests/test_components.py
```
*Result: 7 modules passed with zero errors.*

### 3. Frontend Production Build Verification
```powershell
cd frontend
npm run build
```
*Result: Vite build completed in 1.55s with 0 errors.*

---

## 📁 Comprehensive Folder Structure

```
Flood_risk_prediction/
├── backend/                                # FastAPI High-Performance Backend
│   ├── api/
│   │   ├── dashboard.py                    # Macro KPIs & EDA endpoints
│   │   ├── dataset.py                      # Dataset query & pagination
│   │   ├── health.py                       # Service readiness checks
│   │   ├── incidents.py                    # Incident center management
│   │   ├── map.py                          # Spatial observations
│   │   ├── models.py                       # Model benchmark endpoints
│   │   ├── predict.py                      # Prediction & scenario simulation
│   │   ├── real_forecast.py                # Real Tamil Nadu telemetry & forecasting API
│   │   └── routes.py                       # NetworkX evacuation route optimizer
│   ├── services/
│   │   ├── data_service.py                 # Dataset service layer
│   │   ├── incident_service.py             # Incident generation & triage
│   │   ├── ml_service.py                   # Synthetic benchmark model service
│   │   ├── real_forecast_service.py        # Real 6h telemetry forecasting service
│   │   └── routing_service.py              # Graph route optimization service
│   └── main.py                             # Master FastAPI application entrypoint
│
├── data/
│   ├── raw/
│   │   ├── rainfall.csv                    # Tamil Nadu hourly rainfall telemetry (161,593 rows)
│   │   └── river_water.csv                 # Tamil Nadu hourly river stage telemetry (72,875 rows)
│   └── processed/
│       ├── cleaned_river_water.parquet     # Resampled 1-hour river telemetry
│       ├── cleaned_station_features.parquet# 40,591 leakage-free 6h forecast records
│       └── station_metadata.json           # Coordinates, date ranges, and quantiles
│
├── frontend/                               # React 19 + TypeScript + Tailwind CSS Frontend
│   ├── src/
│   │   ├── components/layout/              # Header, Sidebar (with Telemetry navigation), MainLayout
│   │   ├── pages/
│   │   │   ├── DashboardPage.tsx           # Command Center
│   │   │   ├── DataExplorerPage.tsx        # Dataset Explorer
│   │   │   ├── EvacuationPage.tsx          # Evacuation Route Studio
│   │   │   ├── IncidentsPage.tsx           # Incident Center
│   │   │   ├── MapPage.tsx                 # Interactive Map
│   │   │   ├── MethodologyPage.tsx         # Architectural Methodology
│   │   │   ├── ModelPerformancePage.tsx    # Synthetic Model Benchmarks
│   │   │   ├── PredictPage.tsx             # Risk Prediction Lab
│   │   │   ├── SimulatorPage.tsx           # What-If Simulator
│   │   │   └── TamilNaduForecastPage.tsx   # Real Telemetry & 6h Hydrograph Forecasting
│   │   ├── services/floodApi.ts            # Typed Axios API client
│   │   ├── types/index.ts                  # TypeScript interface definitions
│   │   └── App.tsx                         # Master React Router navigation
│   ├── package.json
│   └── vite.config.ts
│
├── models/                                 # Serialized Machine Learning Artifacts
│   ├── flood_model.joblib                  # Synthetic benchmark Random Forest pipeline
│   ├── model_metrics.json                  # Synthetic benchmark evaluation metrics
│   ├── real_water_level_model.joblib       # Real telemetry multi-station model bundle
│   └── real_model_metrics.json             # Real telemetry chronological benchmark metrics
│
├── reports/                                # Formal Scientific & Audit Reports
│   ├── REAL_DATA_AUDIT.md                  # Comprehensive Phase 1 raw data audit
│   ├── REAL_MODEL_EVALUATION.md            # Comprehensive Phase 4 model benchmark evaluation
│   └── IMPLEMENTATION_SUMMARY.md           # Implementation, methodology & handoff summary
│
├── src/                                    # Reusable Python Preprocessing & Modeling
│   ├── config.py                           # Paths, feature bounds, presets, and constants
│   ├── real_data_preprocessor.py           # Real telemetry resampling & feature generation
│   ├── real_model_trainer.py               # Real telemetry model trainer & persistence benchmark
│   ├── data_loader.py                      # Synthetic dataset loader & schema validator
│   ├── model_trainer.py                    # Synthetic benchmark trainer
│   ├── predictor.py                        # Synthetic prediction & explainability
│   └── route_optimizer.py                  # NetworkX graph construction & routing algorithms
│
├── tests/
│   ├── test_real_forecasting.py            # Real telemetry pipeline test suite (8 tests)
│   └── test_components.py                  # Core components test suite (7 modules)
│
├── flood_risk_dataset_india.csv            # Original synthetic India dataset (10,000 records)
├── MODEL_AUDIT_REPORT.md                   # Synthetic dataset mathematical audit report
└── requirements.txt                        # Project dependencies
```

---

## 📜 Operational Limitations & Ethical Disclosure

1. **Statutory Flood Danger Thresholds:** Official CWC or State Disaster Management Authority statutory warning marks and danger levels are not published in the National Water Data Portal export for these specific minor state telemetry sites. FloodGuard AI outputs physical stage in meters ($m$) with historical percentiles (p90, p99) rather than inventing ungrounded warning labels.
2. **Telemetry Gaps:** All telemetry sensors experience seasonal outages or transmission gaps during dry seasons. The pipeline strictly excludes gap boundaries to prevent target leakage.
3. **Operational Authority:** Real-world crisis evacuations and emergency declarations must always follow official directives issued by the **Central Water Commission (CWC)**, **India Meteorological Department (IMD)**, **National Disaster Response Force (NDRF)**, and the **Tamil Nadu State Disaster Management Authority (TNSDMA)**.
