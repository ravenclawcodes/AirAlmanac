
<div align="center">

# 🌍 AirAlmanac

### AQI and pollutant prediction for Delhi and Bengaluru

[![Live App](https://img.shields.io/badge/Live%20App-Open%20AirAlmanac-087f8c?style=for-the-badge)](https://airalmanac-dlgbv4tmepdogofgluwxx2.streamlit.app)
[![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-App-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://streamlit.io/)
[![License](https://img.shields.io/badge/License-Informational-lightgrey?style=for-the-badge)](#-terms-and-disclaimer)

**[🚀 Open the live AirAlmanac website](https://airalmanac-dlgbv4tmepdogofgluwxx2.streamlit.app)**

</div>

---

## ✨ What is AirAlmanac?

AirAlmanac is an interactive Streamlit application that predicts daily **Air
Quality Index (AQI)** and six pollutant concentrations:

- PM2.5
- PM10
- NO2
- SO2
- CO
- Ozone

Users select a city and date, and the app uses separate Random Forest models for
**Delhi** and **Bengaluru** to generate predictions. It also:

- Converts pollutant concentrations into pollutant-specific AQI values
- Displays estimated prediction ranges using fixed mean absolute errors
- Assigns an AQI category and color
- Provides category-specific health precautions
- Includes a responsive light theme and a toggleable dark theme

> **Important:** Predictions are based on historical data and are intended for
> educational and informational use. They are not real-time official AQI reports
> and must not replace medical or emergency guidance.

---

## 🚀 Try it online

The deployed app is available at:

**https://airalmanac-dlgbv4tmepdogofgluwxx2.streamlit.app**

No installation is required to use the hosted app.

---

## 🧭 How the app works

```text
User selects city + date
          ↓
app.py creates date features
          ↓
holidays_marker.py adds holiday and weekday values
          ↓
backend_processing.py loads seven city-specific models
          ↓
Random Forest predictions are generated
          ↓
AQI_Calc_Using_Params.py calculates pollutant-based AQI
          ↓
app.py displays ranges, grades, colors, and precautions
```

The five model features are:

| Feature | Meaning |
|---|---|
| `Date` | Day of the month |
| `Month` | Month number |
| `Year` | Calendar year |
| `Holidays_Count` | `1` for a holiday, `0` for a working day |
| `Days` | Weekday number: Monday `1` through Sunday `7` |

---

## 🖥️ Run locally

### 1. Clone the repository

```powershell
git clone https://github.com/ravenclawcodes/AirAlmanac.git
cd AirAlmanac
```

### 2. Create a virtual environment

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
python -m pip install -r requirements.txt
```

### 4. Start Streamlit

```powershell
python -m streamlit run app.py
```

Open `http://localhost:8501` in your browser.

### Deployment versions

The repository pins the model-compatible environment:

- Python 3.12 through `.python-version` and `runtime.txt`
- scikit-learn 1.5.1 through `requirements.txt`

These pins prevent pickle compatibility errors when loading the trained Random
Forest models.

---

## 📁 Project structure

```text
AirAlmanac/
├── app.py                         # Streamlit UI and application entry point
├── build_city_datasets.py         # Rebuilds city and combined datasets
├── eval_models.py                 # Model evaluation and chart generation
├── inspect_model.py                # Standalone model inspection utility
├── test.py                         # Small baseline comparison utility
├── requirements.txt                # Python dependencies
├── runtime.txt                     # Streamlit Cloud Python runtime
├── .python-version                 # Local/deployment Python version
├── .streamlit/
│   └── config.toml                 # Streamlit theme configuration
├── AQI_Cal/
│   └── AQI_*.xlsx                  # CSV-text AQI breakpoint tables
├── Final_Datasets/
│   ├── Bengaluru/                  # Bengaluru yearly and combined datasets
│   ├── DELHI/                      # Delhi yearly and combined datasets
│   ├── List_of_holidays_all_years.csv
│   └── final_dataset.csv           # Combined two-city dataset
├── Models/
│   ├── Bengaluru/                  # Seven Bengaluru Random Forest models
│   └── Delhi/                      # Seven Delhi Random Forest models
├── Python_Programs/
│   ├── AQI_Calc_Using_Params.py    # Pollutant-to-AQI calculation
│   ├── backend_processing.py       # Model loading and prediction backend
│   ├── holidays_marker.py          # Holiday and weekday feature logic
│   └── train_city_models.py        # City model training CLI
└── evaluation_output/
    ├── metrics_*.csv                # Evaluation metrics
    ├── predictions_2024.csv        # Held-out 2024 predictions
    └── fig*.png                    # Evaluation charts
```

---

## 🔎 File-by-file guide

### Root-level files

| File | Description |
|---|---|
| `app.py` | Main Streamlit application. It discovers available cities, renders the date/city form, calls the prediction backend, calculates display ranges, and renders the light/dark UI. |
| `build_city_datasets.py` | Loads yearly city CSV files, validates required columns, removes header whitespace, rejects duplicate headers, sorts records, and writes city/combined `final_dataset.csv` files. |
| `eval_models.py` | Trains held-out models for 2022-2024 tests, compares them with a month-average baseline, calculates metrics, and creates evaluation CSV/PNG outputs. |
| `inspect_model.py` | Loads a model with `pickle` and prints its type, tree count, input count, feature importances, and sample prediction. It currently targets the legacy root-level `Models/CO_model.pkl` path. |
| `test.py` | Small baseline comparison script that calculates monthly-average prediction error for all targets across both cities. |
| `requirements.txt` | Runtime dependencies. `scikit-learn` is pinned to 1.5.1 for compatibility with the saved model files. |
| `runtime.txt` | Requests Python 3.12 on Streamlit Community Cloud. |
| `.python-version` | Pins Python 3.12 for compatible local/runtime tooling. |
| `.gitignore` | Excludes local virtual environments, Python caches, environment files, logs, and old notebook/data-preparation artifacts. |
| `Information_About_Datasets.txt` | Dataset conventions for holiday flags, weekday numbering, units, and missing-value handling. |

### `app.py` behavior

- Configures the page title, icon, wide layout, and custom CSS.
- Displays a visible **🌙 Dark theme** toggle.
- Uses `available_cities()` to show only cities with complete model sets.
- Uses the current date as the initial form value.
- Calls `main_function()` for all seven model predictions.
- Calls `AQI_Using_Params()` for pollutant-based AQI.
- Applies fixed MAE values to create pollutant ranges:
  - PM2.5: 23.14
  - PM10: 51.40
  - NO2: 9.55
  - SO2: 10
  - CO: 0.25
  - Ozone: 18
- Displays AQI/category color, pollutant cards, overall grade, precautions,
  dataset details, terms, and disclaimer.

### Streamlit configuration

| File | Description |
|---|---|
| `.streamlit/config.toml` | Defines the base Streamlit theme colors. The custom light/dark palettes are also injected from `app.py`. |

### Python modules

| File | Description |
|---|---|
| `Python_Programs/backend_processing.py` | Central runtime backend. It discovers supported cities, validates model files, loads and caches the seven models, creates model features, predicts targets, assigns AQI grades/colors, and returns precautions. |
| `Python_Programs/holidays_marker.py` | Converts a date into `Holidays_Count` and `Days`. It uses Karnataka holidays for Bengaluru and national India holidays for Delhi. Sundays are always marked as holidays. |
| `Python_Programs/AQI_Calc_Using_Params.py` | Reads the pollutant breakpoint tables, linearly interpolates concentration to AQI, and returns the highest pollutant-specific AQI and six category colors. |
| `Python_Programs/train_city_models.py` | Command-line model trainer. It validates the city dataset, uses the latest year as validation, trains final models on all available rows, and writes `.pkl` files. |

#### `backend_processing.py`

- `MODEL_FILES` maps logical targets to model filenames.
- `_model_directory()` supports city folders and a legacy Delhi root model path.
- `available_cities()` returns cities with all seven model files.
- `_load_city_models()` caches loaded model objects.
- `main_function()` creates a five-column pandas DataFrame and calls all models.
- `AQI_grade()` maps AQI to Good, Satisfactory, Moderate, Poor, Very Poor, or
  Severe.
- `color_code_AQI()` maps AQI ranges to category colors.
- `Precautions()` returns five precaution strings for the AQI category.

#### `train_city_models.py`

Run one city at a time:

```powershell
python Python_Programs/train_city_models.py --city Delhi
python Python_Programs/train_city_models.py --city Bengaluru
```

Training behavior:

- Required features: `Date`, `Month`, `Year`, `Holidays_Count`, `Days`
- Targets: `AQI`, `PM2.5`, `PM10`, `NO2`, `SO2`, `CO`, `Ozone`
- Latest year is held out for validation
- Final models are trained on all available target rows
- Validation MAE/RMSE is printed
- `random_state=42` and `n_jobs=-1` are used

Model settings:

| Target | Trees | Maximum depth |
|---|---:|---:|
| AQI | 300 | 20 |
| PM2.5 | 100 | 20 |
| CO | 200 | 20 |
| PM10 | 100 | Unlimited |
| NO2 | 100 | Unlimited |
| SO2 | 100 | Unlimited |
| Ozone | 100 | Unlimited |

---

## 📊 Data and AQI lookup tables

### Yearly dataset schema

The daily CSV files use:

```text
Date, Month, Year, Holidays_Count, Days,
PM2.5, PM10, NO2, SO2, CO, Ozone, AQI
```

City-level combined files add a `City` column. The combined
`Final_Datasets/final_dataset.csv` contains both cities.

### Dataset files

| Dataset | Rows | Coverage |
|---|---:|---|
| `Final_Datasets/Bengaluru/2021_Data.csv` | 365 | 2021 |
| `Final_Datasets/Bengaluru/2022_Data.csv` | 364 | 2022 |
| `Final_Datasets/Bengaluru/2023_Data.csv` | 365 | 2023 |
| `Final_Datasets/Bengaluru/2024_Data.csv` | 366 | 2024 |
| `Final_Datasets/Bengaluru/final_dataset.csv` | 1,460 | 2021-2024 |
| `Final_Datasets/DELHI/2021_Data.csv` | 365 | 2021 |
| `Final_Datasets/DELHI/2022_Data.csv` | 365 | 2022 |
| `Final_Datasets/DELHI/2023_Data.csv` | 365 | 2023 |
| `Final_Datasets/DELHI/2024_Data.csv` | 366 | 2024 |
| `Final_Datasets/DELHI/final_dataset.csv` | 1,461 | 2021-2024 |
| `Final_Datasets/final_dataset.csv` | 2,921 | Both cities, 2021-2024 |
| `Final_Datasets/List_of_holidays_all_years.csv` | 1,461 | Date-to-holiday lookup |

The `final_dataset.csv` files are generated artifacts. `build_city_datasets.py`
recreates them from yearly source files.

### AQI breakpoint files

The six files in `AQI_Cal/` have `.xlsx` names but contain comma-separated text.
They are loaded by pandas with `read_csv()`.

| File | Pollutant | Concentration ranges |
|---|---|---|
| `AQI_CO.xlsx` | CO (`mg/m³`) | 0-1, 1.1-2, 2.1-10, 10.1-17, 17.1-34, 34.1-100 |
| `AQI_NO2.xlsx` | NO2 (`µg/m³`) | 0-40, 41-80, 81-180, 181-280, 281-400, 401-1000 |
| `AQI_O3.xlsx` | Ozone (`µg/m³`) | 0-50, 51-100, 101-168, 169-208, 209-748, 749-10000 |
| `AQI_PM10.xlsx` | PM10 (`µg/m³`) | 0-50, 51-100, 101-250, 251-350, 351-430, 431-1000 |
| `AQI_PM25.xlsx` | PM2.5 (`µg/m³`) | 0-30, 31-60, 61-90, 91-120, 121-250, 251-1000 |
| `AQI_SO2.xlsx` | SO2 (`µg/m³`) | 0-40, 41-80, 81-380, 381-800, 801-1600, 1601-10000 |

All tables use:

| AQI range | Category |
|---:|---|
| 0-50 | Good |
| 51-100 | Satisfactory |
| 101-200 | Moderate |
| 201-300 | Poor |
| 301-400 | Very Poor |
| 401-500 | Severe |

---

## 🤖 Trained models

`Models/Delhi/` and `Models/Bengaluru/` each contain seven pickled
`RandomForestRegressor` objects:

| Logical target | Filename |
|---|---|
| AQI | `AQI_model.pkl` |
| PM2.5 | `PM2,5_model.pkl` |
| PM10 | `PM10_model.pkl` |
| NO2 | `NO2_model.pkl` |
| SO2 | `SO2_model.pkl` |
| CO | `CO_model.pkl` |
| Ozone | `Ozone_model.pkl` |

The models accept five features in this exact order:

```text
Date, Month, Year, Holidays_Count, Days
```

The `.pkl` files are binary artifacts and require a compatible scikit-learn
version. This repository pins scikit-learn 1.5.1 to preserve compatibility.

---

## 🧪 Evaluation outputs

`eval_models.py` creates:

- `evaluation_output/metrics_all.csv`
- `evaluation_output/metrics_2024.csv`
- `evaluation_output/predictions_2024.csv`
- `evaluation_output/aqi_feature_importance.csv`
- Eight PNG charts covering relative error, timelines, scatter plots, error
  distribution, monthly AQI, walk-forward stability, feature importance, and
  AQI category matrices

The evaluation uses time-based splits so the test year is never included in
training. It compares Random Forest predictions against a month-average baseline.

---

## 🎨 Interface

The UI includes:

- Responsive cards and columns
- Gradient page background
- Modern form controls
- AQI and pollutant category colors
- Hover effects and mobile breakpoints
- A session-persistent dark theme toggle
- Expandable dataset and terms sections

The dark theme is implemented in `app.py` and overrides the base CSS variables
for backgrounds, cards, text, borders, inputs, expanders, and shadows.

---

## ⚠️ Current caveats

- `inspect_model.py` expects a legacy root-level `Models/CO_model.pkl`, while the
  current project stores models under city folders.
- The AQI lookup files use `.xlsx` names but contain CSV text.
- `AQI_Calc_Using_Params.py` assumes pollutant concentrations fall within lookup
  table bounds.
- `build_city_datasets.py` and `train_city_models.py` print status/metrics but do
  not write a separate training report.
- The application uses historical data and should not be considered a real-time
  official AQI service.

---

## 📜 Terms and disclaimer

AirAlmanac is provided for educational and informational purposes only. It is
not intended for medical, emergency, or legal decisions.

- Predictions are based on historical 2021-2024 data.
- Predictions may not match official real-time AQI reports.
- The developer is not responsible for actions taken from the app's output.
- Dataset sources include publicly available CPCB-related data.
- The app is not a substitute for official government environmental or health
  information.

---

## 👤 Author

Created by: Team airalmanacs(Asad,Shaurya,Rohan,Arpith)

Repository:
https://github.com/ravenclawcodes/AirAlmanac

Live app:
https://airalmanac-dlgbv4tmepdogofgluwxx2.streamlit.app
