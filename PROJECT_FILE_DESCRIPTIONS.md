# Project File Descriptions

This document describes every project-owned file in `C:\aqi`. It covers source code,
configuration, datasets, lookup tables, trained models, and generated cache files.

The local `.venv\` directory is a Python 3.12 virtual environment and is not part of
the application source. Its installed package files are therefore summarized as a
directory rather than listed individually.

## Project overview

The application predicts AQI and six pollutant concentrations for a selected date
and city. It is a Streamlit app backed by separate Random Forest models for Delhi
and Bengaluru. The prediction pipeline is:

1. The user selects a city and date in `app.py`.
2. `backend_processing.py` converts the date into model features.
3. `holidays_marker.py` marks the date as a holiday and identifies its weekday.
4. Seven city-specific models predict AQI, PM2.5, PM10, NO2, SO2, CO, and ozone.
5. `AQI_Calc_Using_Params.py` calculates pollutant-based AQI values from breakpoint tables.
6. `app.py` displays ranges, AQI grades, colors, and precautions.

## Root-level files

| File | Purpose and important details |
|---|---|
| `README.md` | Project overview and user-facing documentation. It contains a deployed Streamlit URL, feature list, model description, requirements, dataset link, and author credit. It is stored in UTF-16 text encoding and describes the project primarily as a Delhi-focused app. |
| `Information_About_Datasets.txt` | Short dataset notes. It explains the `Holidays_Count` values (`1` holiday, `0` working day), weekday numbering (`1` Monday through `7` Sunday), pollutant units (`µg/m³` except CO in `mg/m³`), and how missing values were approximated. |
| `requirements.txt` | Runtime dependency list: `streamlit`, `pandas`, `scikit-learn`, `holidays`, and `datetime`. `datetime` is normally a Python standard-library module, but it is listed here as a package requirement. |
| `.gitignore` | Ignores old notebook/data-preparation artifacts: `Holidays_Festivals.ipynb`, `Python_Notebooks`, `Testing.ipynb`, Python cache directories, `Project_Summery.txt`, and `Data_Preparation`. |
| `app.py` | Main Streamlit web application. It discovers complete city model sets, presents a city/date form, calls `main_function()` and `AQI_Using_Params()`, adds MAE-based pollutant ranges, and renders AQI grade, pollutant cards, precautions, dataset information, terms, and disclaimer. |
| `build_city_datasets.py` | Rebuilds city-level and combined CSV datasets from yearly files. It validates required columns, trims header whitespace, rejects duplicate headers, keeps only required columns, adds a `City` column, sorts rows by date, and writes `final_dataset.csv` files. |
| `inspect_model.py` | Small model inspection utility. It hard-codes `Models/CO_model.pkl`, loads it with `pickle`, and prints the model type, number of trees, input count, feature importances, and a sample CO prediction. The current city-folder layout means it expects a legacy root-level CO model file. |

### `app.py` in more detail

- Uses `st.set_page_config()` for page icon, title, and wide layout.
- Calls `available_cities()` to find cities with all seven model files.
- Displays an informational caption if Bengaluru models are not available.
- Uses `datetime.date.today()` as the initial date.
- Calls `main_function()` for the seven model predictions.
- Calls `AQI_Using_Params()` to calculate pollutant-based AQI.
- Uses fixed MAE values for display ranges:
  - PM2.5: 23.14
  - PM10: 51.40
  - NO2: 9.55
  - SO2: 10
  - CO: 0.25
  - Ozone: 18
- Uses `AQI_Using_Params()`'s returned AQI as the lower display value and the
  model-predicted AQI as the upper display value.
- Renders all pollutant values with their units and category colors.
- Includes a dataset-link expander and a terms/disclaimer expander.

## Streamlit configuration

| File | Purpose and important details |
|---|---|
| `.streamlit\config.toml` | Streamlit theme configuration. It sets a green primary color, a pale-blue background, a light secondary background, and dark text. |

## AQI breakpoint lookup files

`AQI_Cal\` contains six files with `.xlsx` extensions. They are not ZIP-based
Excel workbooks; each file is plain comma-separated text. `AQI_Calc_Using_Params.py`
loads them with `pandas.read_csv()`, so the extension does not affect runtime behavior.

Each lookup file has six breakpoint rows and these columns:

- `Index`: AQI category number from 1 to 6.
- `AQI_Low`, `AQI_High`: AQI range for that category.
- `Low`, `High`: pollutant concentration range for that category.

| File | Pollutant and breakpoint ranges |
|---|---|
| `AQI_Cal\AQI_CO.xlsx` | CO in `mg/m³`. Ranges: 0-1, 1.1-2, 2.1-10, 10.1-17, 17.1-34, 34.1-100. |
| `AQI_Cal\AQI_NO2.xlsx` | NO2 in `µg/m³`. Ranges: 0-40, 41-80, 81-180, 181-280, 281-400, 401-1000. |
| `AQI_Cal\AQI_O3.xlsx` | Ozone in `µg/m³`. Ranges: 0-50, 51-100, 101-168, 169-208, 209-748, 749-10000. |
| `AQI_Cal\AQI_PM10.xlsx` | PM10 in `µg/m³`. Ranges: 0-50, 51-100, 101-250, 251-350, 351-430, 431-1000. |
| `AQI_Cal\AQI_PM25.xlsx` | PM2.5 in `µg/m³`. Ranges: 0-30, 31-60, 61-90, 91-120, 121-250, 251-1000. |
| `AQI_Cal\AQI_SO2.xlsx` | SO2 in `µg/m³`. Ranges: 0-40, 41-80, 81-380, 381-800, 801-1600, 1601-10000. |

All six files use the same AQI category ranges:

| Index | AQI range | Category |
|---:|---:|---|
| 1 | 0-50 | Good |
| 2 | 51-100 | Satisfactory |
| 3 | 101-200 | Moderate |
| 4 | 201-300 | Poor |
| 5 | 301-400 | Very Poor |
| 6 | 401-500 | Severe |

## Python modules

| File | Purpose and important details |
|---|---|
| `Python_Programs\AQI_Calc_Using_Params.py` | Converts model-predicted pollutant concentrations into pollutant-specific AQI values. It calls `main_function()`, reads each breakpoint file, linearly interpolates within the matching concentration range, and returns the highest pollutant AQI plus category color codes. |
| `Python_Programs\backend_processing.py` | Central runtime backend. It discovers supported cities, loads and caches all seven model files, creates a five-column prediction DataFrame, predicts AQI/pollutants, maps AQI to grades/colors, and returns precaution lists. |
| `Python_Programs\holidays_marker.py` | Builds the two calendar features consumed by the models. It uses `holidays.India()` for Delhi and `holidays.India(subdiv="KA")` for Bengaluru, marks official holidays as `1`, marks Sundays as holidays, and returns the weekday number `1`-`7`. |
| `Python_Programs\train_city_models.py` | CLI training program for one city. It reads the city `final_dataset.csv`, validates required columns and features, uses the latest year as a holdout, trains a final model on all available target rows, and writes seven `.pkl` files. |

### `Python_Programs\AQI_Calc_Using_Params.py` in more detail

- The pollutant order is PM2.5, PM10, NO2, SO2, CO, and Ozone.
- For each predicted concentration, it finds the row whose `Low` value is
  less than or equal to the concentration.
- It calculates:
  `AQI = ((AQI_High - AQI_Low) / (High - Low)) * (concentration - Low) + AQI_Low`.
- It only appends a pollutant AQI if it is lower than the model-predicted AQI.
- The final AQI is the largest calculated pollutant AQI.
- It returns six color values, one for each pollutant category.
- It assumes concentrations fall within a lookup range; values outside the table
  can produce stale or invalid results.

### `Python_Programs\backend_processing.py` in more detail

- `MODEL_ROOT` points to the project-level `Models\` directory.
- `MODEL_FILES` maps logical targets to city model filenames:
  `AQI`, `PM25`, `PM10`, `NO2`, `SO2`, `CO`, and `O3`.
- `SUPPORTED_CITIES` is `("Delhi", "Bengaluru")`.
- `_model_directory()` checks the city folder and also permits legacy Delhi
  models directly under `Models\`.
- `available_cities()` returns only cities with a complete seven-model set.
- `_load_city_models()` caches a city's loaded models with `lru_cache`.
- `main_function()` constructs a DataFrame with columns
  `Date`, `Month`, `Year`, `Holidays_Count`, and `Days`.
- `AQI_grade()` maps AQI to Good, Satisfactory, Moderate, Poor, Very Poor,
  or Severe.
- `color_code_AQI()` maps the same ranges to six hex colors.
- `Precautions()` returns five precaution strings for the matching AQI range.

### `Python_Programs\train_city_models.py` in more detail

- CLI usage: `python Python_Programs\train_city_models.py --city Delhi` or
  `--city Bengaluru`.
- Required feature columns are `Date`, `Month`, `Year`, `Holidays_Count`, and
  `Days`.
- Target columns are `AQI`, `PM2.5`, `PM10`, `NO2`, `SO2`, `CO`, and `Ozone`.
- Feature values are converted to numeric and checked for missing/non-numeric
  values.
- The latest year is used as validation; earlier years are used for validation
  training.
- Validation MAE and RMSE are printed but not saved to a report.
- The final model is fitted on all rows available for that target.
- Model settings:
  - AQI: 300 trees, max depth 20
  - PM2.5: 100 trees, max depth 20
  - CO: 200 trees, max depth 20
  - PM10, NO2, SO2, Ozone: 100 trees, unrestricted depth
- `random_state=42` and `n_jobs=-1` are used for reproducibility and parallelism.

## Dataset files

The yearly files contain daily observations. Their schema is:

`Date`, `Month`, `Year`, `Holidays_Count`, `Days`, `PM2.5`, `PM10`, `NO2`,
`SO2`, `CO`, `Ozone`, `AQI`.

The city `final_dataset.csv` files add a `City` column. The combined
`Final_Datasets\final_dataset.csv` contains all city rows and the `City` column.

### Bengaluru yearly datasets

| File | Rows | Date coverage | Role |
|---|---:|---|---|
| `Final_Datasets\Bengaluru\2021_Data.csv` | 365 | 2021 | Raw yearly Bengaluru observations. |
| `Final_Datasets\Bengaluru\2022_Data.csv` | 364 | 2022 | Raw yearly Bengaluru observations; 2022 has 364 rows. |
| `Final_Datasets\Bengaluru\2023_Data.csv` | 365 | 2023 | Raw yearly Bengaluru observations. |
| `Final_Datasets\Bengaluru\2024_Data.csv` | 366 | 2024 leap year | Raw yearly Bengaluru observations. |
| `Final_Datasets\Bengaluru\final_dataset.csv` | 1,460 | 2021-2024 | Combined Bengaluru rows with a `City` column. |

### Delhi yearly datasets

| File | Rows | Date coverage | Role |
|---|---:|---|---|
| `Final_Datasets\DELHI\2021_Data.csv` | 365 | 2021 | Raw yearly Delhi observations. |
| `Final_Datasets\DELHI\2022_Data.csv` | 365 | 2022 | Raw yearly Delhi observations. |
| `Final_Datasets\DELHI\2023_Data.csv` | 365 | 2023 | Raw yearly Delhi observations. |
| `Final_Datasets\DELHI\2024_Data.csv` | 366 | 2024 leap year | Raw yearly Delhi observations. |
| `Final_Datasets\DELHI\final_dataset.csv` | 1,461 | 2021-2024 | Combined Delhi rows with a `City` column. |

### Other dataset files

| File | Rows/columns | Purpose and important details |
|---|---|---|
| `Final_Datasets\final_dataset.csv` | 2,921 rows; 13 columns | Combined Delhi and Bengaluru dataset. It contains the city-level combined rows in city order and includes `City`. |
| `Final_Datasets\List_of_holidays_all_years.csv` | 1,461 rows; 2 columns | Date-to-holiday lookup table. Columns are `date` and `holiday`; the date format is `DD-MM-YYYY`, and holiday is `0` or `1`. It covers 2021-2024. |

The `final_dataset.csv` files are generated artifacts. `build_city_datasets.py`
recreates them from yearly files, but the yearly files are the primary source
datasets. The combined file is intended to support cross-city analysis, while
training uses the city-specific combined file.

## Trained model files

All model files are pickled `sklearn.ensemble.RandomForestRegressor` objects.
They accept five numeric features in this order:

`Date`, `Month`, `Year`, `Holidays_Count`, `Days`.

The model files are not portable source code; they must be loaded with a
compatible scikit-learn version. The project uses the same target-specific
training settings for both cities.

### Bengaluru models

| File | Approximate size | Target and settings |
|---|---:|---|
| `Models\Bengaluru\AQI_model.pkl` | 38.4 MB | AQI; 300 trees; max depth 20. |
| `Models\Bengaluru\CO_model.pkl` | 24.8 MB | CO; 200 trees; max depth 20. |
| `Models\Bengaluru\NO2_model.pkl` | 13.3 MB | NO2; 100 trees; unrestricted depth. |
| `Models\Bengaluru\Ozone_model.pkl` | 13.3 MB | Ozone; 100 trees; unrestricted depth. |
| `Models\Bengaluru\PM10_model.pkl` | 13.3 MB | PM10; 100 trees; unrestricted depth. |
| `Models\Bengaluru\PM2,5_model.pkl` | 13.3 MB | PM2.5; 100 trees; max depth 20. |
| `Models\Bengaluru\SO2_model.pkl` | 13.2 MB | SO2; 100 trees; unrestricted depth. |

### Delhi models

| File | Approximate size | Target and settings |
|---|---:|---|
| `Models\Delhi\AQI_model.pkl` | 17.4 MB | AQI; 300 trees; max depth 20. |
| `Models\Delhi\CO_model.pkl` | 7.8 MB | CO; 200 trees; max depth 20. |
| `Models\Delhi\NO2_model.pkl` | 9.3 MB | NO2; 100 trees; unrestricted depth. |
| `Models\Delhi\Ozone_model.pkl` | 9.3 MB | Ozone; 100 trees; unrestricted depth. |
| `Models\Delhi\PM10_model.pkl` | 9.3 MB | PM10; 100 trees; unrestricted depth. |
| `Models\Delhi\PM2,5_model.pkl` | 16.8 MB | PM2.5; 100 trees; max depth 20. |
| `Models\Delhi\SO2_model.pkl` | 9.3 MB | SO2; 100 trees; unrestricted depth. |

The filename `PM2,5_model.pkl` intentionally contains a comma to match the
project's target naming convention. The logical target is `PM2.5`.

## Generated Python cache files

These files are generated by Python's bytecode compiler and are not maintained
source. They can be deleted and recreated when the corresponding `.py` file is
imported or executed.

| File | Generated from |
|---|---|
| `Python_Programs\__pycache__\AQI_Calc_Using_Params.cpython-312.pyc` | `AQI_Calc_Using_Params.py` |
| `Python_Programs\__pycache__\backend_processing.cpython-312.pyc` | `backend_processing.py` |
| `Python_Programs\__pycache__\holidays_marker.cpython-312.pyc` | `holidays_marker.py` |
| `Python_Programs\__pycache__\train_city_models.cpython-312.pyc` | `train_city_models.py` |
| `__pycache__\streamlit.cpython-312.pyc` | A generated/imported `streamlit` bytecode cache at the project root |

## Local virtual environment

`.venv\` is a local Python 3.12 virtual environment created from
`C:\Users\Admin\AppData\Local\Programs\Python\Python312\python.exe`. It contains:

- `pyvenv.cfg`: interpreter/version configuration.
- `Scripts\`: Windows virtual-environment executables.
- `Lib\`: installed Python packages and standard-library copies.
- `Include\`, `share\`, and `etc\`: package headers, shared resources, and
  configuration support.

This directory is a local dependency/runtime artifact, not application source.
It is not tracked by the project documentation at individual package-file level.

## Runtime and generation relationships

- `app.py` imports `backend_processing.py` and `AQI_Calc_Using_Params.py`.
- `backend_processing.py` imports `holidays_marker.py`.
- `AQI_Calc_Using_Params.py` imports `backend_processing.py` and reads the six
  `AQI_Cal\*.xlsx` CSV-text tables.
- `backend_processing.py` loads models from `Models\<city>\`.
- `holidays_marker.py` uses the `holidays` package and Python's `datetime`.
- `build_city_datasets.py` reads yearly files under `Final_Datasets\` and writes
  city/combined `final_dataset.csv` files.
- `train_city_models.py` reads the city `final_dataset.csv` files and writes
  the model `.pkl` files.
- `inspect_model.py` is a standalone diagnostic utility and currently expects
  a legacy root-level `Models\CO_model.pkl`.

## Current project caveats

- `README.md` primarily documents Delhi even though the runtime supports both
  Delhi and Bengaluru.
- The AQI lookup files use `.xlsx` names but contain CSV text.
- `inspect_model.py` is not aligned with the current city-folder model layout.
- `build_city_datasets.py` and `train_city_models.py` print status/metrics but
  do not write a separate training report.
- `AQI_Calc_Using_Params.py` assumes all pollutant concentrations are within
  their lookup-table bounds.
- `.venv\` and Python cache files are local generated artifacts and should not
  be treated as application source.
