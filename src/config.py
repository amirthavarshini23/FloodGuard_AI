"""
FloodGuard AI - Configuration and Constants
Defines dataset schemas, color palettes, paths, and scenario presets.
"""

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "flood_risk_dataset_india.csv"
MODEL_DIR = BASE_DIR / "models"
MODEL_PATH = MODEL_DIR / "flood_model.joblib"
METRICS_PATH = MODEL_DIR / "model_metrics.json"

BRAND_NAME = "FloodGuard AI"
TAGLINE = "Predict Risk. Plan Smarter. Protect Lives."
APP_TITLE = "FloodGuard AI — Flood Risk Intelligence & Evacuation Optimization"

# Exact Dataset Column Names
COL_LATITUDE = "Latitude"
COL_LONGITUDE = "Longitude"
COL_RAINFALL = "Rainfall (mm)"
COL_TEMP = "Temperature (°C)"
COL_HUMIDITY = "Humidity (%)"
COL_DISCHARGE = "River Discharge (m³/s)"
COL_WATER_LEVEL = "Water Level (m)"
COL_ELEVATION = "Elevation (m)"
COL_LAND_COVER = "Land Cover"
COL_SOIL_TYPE = "Soil Type"
COL_POP_DENSITY = "Population Density"
COL_INFRASTRUCTURE = "Infrastructure"
COL_HIST_FLOODS = "Historical Floods"
COL_TARGET = "Flood Occurred"

# Feature Categorizations
NUMERICAL_FEATURES = [
    COL_LATITUDE,
    COL_LONGITUDE,
    COL_RAINFALL,
    COL_TEMP,
    COL_HUMIDITY,
    COL_DISCHARGE,
    COL_WATER_LEVEL,
    COL_ELEVATION,
    COL_POP_DENSITY,
    COL_INFRASTRUCTURE,
    COL_HIST_FLOODS,
]

CATEGORICAL_FEATURES = [
    COL_LAND_COVER,
    COL_SOIL_TYPE,
]

FEATURE_COLUMNS = NUMERICAL_FEATURES + CATEGORICAL_FEATURES

ALL_COLUMNS = [
    COL_LATITUDE,
    COL_LONGITUDE,
    COL_RAINFALL,
    COL_TEMP,
    COL_HUMIDITY,
    COL_DISCHARGE,
    COL_WATER_LEVEL,
    COL_ELEVATION,
    COL_LAND_COVER,
    COL_SOIL_TYPE,
    COL_POP_DENSITY,
    COL_INFRASTRUCTURE,
    COL_HIST_FLOODS,
    COL_TARGET,
]

# Categorical Values
LAND_COVER_OPTIONS = ["Agricultural", "Desert", "Forest", "Urban", "Water Body"]
SOIL_TYPE_OPTIONS = ["Clay", "Loam", "Peat", "Sandy", "Silt"]

# Range Definitions (Empirical bounds for Tamil Nadu telemetry)
FEATURE_BOUNDS = {
    COL_LATITUDE: {"min": 8.0, "max": 13.5, "default": 10.90, "step": 0.01, "unit": "°N"},
    COL_LONGITUDE: {"min": 76.0, "max": 80.5, "default": 78.36, "step": 0.01, "unit": "°E"},
    COL_RAINFALL: {"min": 0.0, "max": 380.0, "default": 120.0, "step": 1.0, "unit": "mm"},
    COL_TEMP: {"min": 15.0, "max": 45.0, "default": 30.0, "step": 0.5, "unit": "°C"},
    COL_HUMIDITY: {"min": 20.0, "max": 100.0, "default": 75.0, "step": 1.0, "unit": "%"},
    COL_DISCHARGE: {"min": 40.0, "max": 4800.0, "default": 1200.0, "step": 25.0, "unit": "m³/s"},
    COL_WATER_LEVEL: {"min": 0.0, "max": 15.0, "default": 4.5, "step": 0.1, "unit": "m"},
    COL_ELEVATION: {"min": 0.0, "max": 2200.0, "default": 120.0, "step": 5.0, "unit": "m"},
    COL_POP_DENSITY: {"min": 50.0, "max": 26000.0, "default": 3500.0, "step": 50.0, "unit": "per km²"},
}

# Theme Palette (Sea Side Color Palette: #26648E, #4F8FC0, #53D2DC, #FFE3B3)
COLORS = {
    # Sea Side Core Swatches (from user reference)
    "sea_deep": "#26648E",        # Deep Sea Blue (Primary Brand)
    "sea_wave": "#4F8FC0",        # Ocean Wave Blue (Secondary Accent)
    "sea_aqua": "#53D2DC",        # Coastal Cyan / Aqua (Vibrant Coastal Highlight)
    "sea_sand": "#FFE3B3",        # Warm Beach Sand / Cream (Warm Accent)
    "sea_sand_light": "#FFF9EE",  # Soft Sand Tint
    "sea_mist": "#F4F8FB",        # Coastal Mist App Background
    "sea_tint": "#EBF3FA",        # Gentle Ocean Surface Tint
    
    # UI Foundations
    "bg_main": "#F4F8FB",         # Coastal Mist App Canvas
    "bg_card": "#FFFFFF",         # Crisp Card Surface
    "bg_surface": "#EBF3FA",      # Subtle Ocean Surface Tint
    "text_primary": "#102A43",    # Deep Oceanic Navy
    "text_secondary": "#334E68",  # Ocean Slate
    "text_muted": "#627D98",      # Coastal Mist Gray
    "border": "#D5E4F0",          # Soft Coastal Wave Border
    "border_light": "#E8F0F7",    # Extra Soft Border
    
    # Semantic Accents
    "accent_primary": "#26648E",   # Deep Sea Blue
    "accent_secondary": "#4F8FC0", # Ocean Wave Blue
    "accent_aqua": "#53D2DC",      # Vibrant Sea Aqua
    "accent_sand": "#FFE3B3",      # Warm Beach Sand
    "accent_light": "#E0F7FA",     # Coastal Cyan Tint
    
    # Disaster Risk Standards
    "risk_low": "#26648E",         # Calm Deep Ocean (Safe)
    "risk_moderate": "#F59E0B",    # Beach Amber Warning
    "risk_high": "#E06D53",        # Sunset Coral Warning
    "risk_critical": "#DC2626",    # Crimson Red Danger
}

# Risk Thresholds
RISK_THRESHOLDS = {
    "Low": {"min": 0.0, "max": 0.35, "color": COLORS["risk_low"], "label": "Low Risk", "badge": "success"},
    "Moderate": {"min": 0.35, "max": 0.65, "color": COLORS["risk_moderate"], "label": "Moderate Risk", "badge": "warning"},
    "High": {"min": 0.65, "max": 0.85, "color": COLORS["risk_high"], "label": "High Risk", "badge": "danger"},
    "Critical": {"min": 0.85, "max": 1.00, "color": COLORS["risk_critical"], "label": "Critical Risk", "badge": "critical"},
}

# Scenario Presets (Tamil Nadu Hydrological Basins & Disaster Events)
SCENARIO_PRESETS = {
    "Chennai Adyar Basin (Cyclone Michaung Inundation 2023)": {
        COL_LATITUDE: 13.0161,
        COL_LONGITUDE: 80.1828,
        COL_RAINFALL: 310.0,
        COL_TEMP: 25.5,
        COL_HUMIDITY: 96.0,
        COL_DISCHARGE: 4200.0,
        COL_WATER_LEVEL: 12.16,
        COL_ELEVATION: 9.5,
        COL_LAND_COVER: "Urban",
        COL_SOIL_TYPE: "Clay",
        COL_POP_DENSITY: 14500.0,
        COL_INFRASTRUCTURE: 0,
        COL_HIST_FLOODS: 1,
        "description": "Historic Cyclone Michaung storm surge over Nandambakkam CheckDam in the Adyar River basin, reaching an all-time record water stage of 12.16m and severe urban inundation across South Chennai."
    },
    "Ramanathapuram Gundar Basin (Kamuthi Flash Flood Surge)": {
        COL_LATITUDE: 9.4172,
        COL_LONGITUDE: 78.3683,
        COL_RAINFALL: 185.0,
        COL_TEMP: 27.0,
        COL_HUMIDITY: 91.0,
        COL_DISCHARGE: 3600.0,
        COL_WATER_LEVEL: 8.4,
        COL_ELEVATION: 18.0,
        COL_LAND_COVER: "Agricultural",
        COL_SOIL_TYPE: "Silt",
        COL_POP_DENSITY: 3200.0,
        COL_INFRASTRUCTURE: 0,
        COL_HIST_FLOODS: 1,
        "description": "Extreme monsoon surge through the Gundar River channel at Kamuthi Bridge, overflowing rural causeways and agricultural polders."
    },
    "Cuddalore Vellar Basin (Virudhachalam Anicut Weir Overflow)": {
        COL_LATITUDE: 11.4781,
        COL_LONGITUDE: 79.3814,
        COL_RAINFALL: 220.0,
        COL_TEMP: 26.0,
        COL_HUMIDITY: 92.0,
        COL_DISCHARGE: 3100.0,
        COL_WATER_LEVEL: 7.2,
        COL_ELEVATION: 23.0,
        COL_LAND_COVER: "Agricultural",
        COL_SOIL_TYPE: "Loam",
        COL_POP_DENSITY: 4800.0,
        COL_INFRASTRUCTURE: 1,
        COL_HIST_FLOODS: 1,
        "description": "High-volume monsoon floodwaters passing over the Virudhachalam masonry weir crest into the lower Vellar basin towards Sethiathope."
    },
    "Sivaganga Upper Gundar (Parthibanur Regulator Peak Release)": {
        COL_LATITUDE: 9.6347,
        COL_LONGITUDE: 78.4717,
        COL_RAINFALL: 155.0,
        COL_TEMP: 28.5,
        COL_HUMIDITY: 88.0,
        COL_DISCHARGE: 2800.0,
        COL_WATER_LEVEL: 8.9,
        COL_ELEVATION: 58.2,
        COL_LAND_COVER: "Water Body",
        COL_SOIL_TYPE: "Clay",
        COL_POP_DENSITY: 2900.0,
        COL_INFRASTRUCTURE: 1,
        COL_HIST_FLOODS: 1,
        "description": "Vaigai-Gundar diversion regulator operating with all sluice gates opened during peak catchment inflow."
    },
    "Thoothukudi Tamirabarani Estuary (South TN Extreme Cloudburst 2023)": {
        COL_LATITUDE: 8.8050,
        COL_LONGITUDE: 78.1450,
        COL_RAINFALL: 380.0,
        COL_TEMP: 24.5,
        COL_HUMIDITY: 98.0,
        COL_DISCHARGE: 4500.0,
        COL_WATER_LEVEL: 10.5,
        COL_ELEVATION: 6.0,
        COL_LAND_COVER: "Urban",
        COL_SOIL_TYPE: "Sandy",
        COL_POP_DENSITY: 8200.0,
        COL_INFRASTRUCTURE: 0,
        COL_HIST_FLOODS: 1,
        "description": "Catastrophic December 2023 cloudburst over southern Tamil Nadu coastal plains producing widespread inundation across Thoothukudi."
    },
    "Coimbatore Siruvani Catchment (Western Ghats Runoff Baseline / Safe)": {
        COL_LATITUDE: 10.9670,
        COL_LONGITUDE: 76.6850,
        COL_RAINFALL: 15.0,
        COL_TEMP: 29.0,
        COL_HUMIDITY: 45.0,
        COL_DISCHARGE: 110.0,
        COL_WATER_LEVEL: 1.2,
        COL_ELEVATION: 420.0,
        COL_LAND_COVER: "Forest",
        COL_SOIL_TYPE: "Loam",
        COL_POP_DENSITY: 850.0,
        COL_INFRASTRUCTURE: 1,
        COL_HIST_FLOODS: 0,
        "description": "Dry season baseline in the foothills of the Western Ghats with stable baseflow and fully functional gravity drainage."
    }
}

# Geographic Macro-Regions in Tamil Nadu (River Basins & Administrative Zones)
MACRO_REGIONS = {
    "Chennai Coastal Basin (Chennai, Tiruvallur, Chengalpattu)": {"lat_range": (12.4, 13.5), "lon_range": (79.5, 80.5)},
    "Vellar & Pennaiyar Basin (Cuddalore, Viluppuram, Kallakurichi)": {"lat_range": (11.2, 12.4), "lon_range": (78.8, 80.0)},
    "Cauvery Delta Basin (Thanjavur, Tiruvarur, Nagapattinam, Trichy)": {"lat_range": (10.3, 11.4), "lon_range": (78.4, 79.9)},
    "Gundar & Southern River Basin (Ramanathapuram, Sivaganga, Virudhunagar)": {"lat_range": (9.1, 10.2), "lon_range": (77.8, 79.2)},
    "Tamirabarani & Deep South Basin (Thoothukudi, Tirunelveli, Tenkasi, Kanyakumari)": {"lat_range": (8.0, 9.3), "lon_range": (77.1, 78.4)},
    "Vaigai & Central Basin (Madurai, Dindigul, Theni)": {"lat_range": (9.7, 10.6), "lon_range": (77.2, 78.5)},
    "Kongu & Western Ghats Zone (Coimbatore, Tiruppur, Erode, Nilgiris, Salem)": {"lat_range": (10.7, 12.0), "lon_range": (76.4, 78.3)},
    "Northern Inland Zone (Vellore, Ranipet, Tirupathur, Dharmapuri, Krishnagiri)": {"lat_range": (12.0, 13.2), "lon_range": (77.8, 79.6)},
}
