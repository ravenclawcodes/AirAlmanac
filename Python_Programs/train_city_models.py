import argparse
import pickle
from pathlib import Path

import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_ROOT = PROJECT_ROOT / "Final_Datasets"
MODEL_ROOT = PROJECT_ROOT / "Models"
FEATURE_COLUMNS = ["Date", "Month", "Year", "Holidays_Count", "Days"]
TARGET_FILES = {
    "AQI": ("AQI_model.pkl", 300, 20),
    "PM2.5": ("PM2,5_model.pkl", 100, 20),
    "PM10": ("PM10_model.pkl", 100, None),
    "NO2": ("NO2_model.pkl", 100, None),
    "SO2": ("SO2_model.pkl", 100, None),
    "CO": ("CO_model.pkl", 200, 20),
    "Ozone": ("Ozone_model.pkl", 100, None),
}
SUPPORTED_CITIES = ("Delhi", "Bengaluru")


def train_city_models(city: str) -> None:
    dataset_path = DATA_ROOT / city / "final_dataset.csv"
    if not dataset_path.is_file():
        raise FileNotFoundError(f"Dataset not found: {dataset_path}")

    frame = pd.read_csv(dataset_path)
    frame.columns = frame.columns.astype(str).str.strip()
    required_columns = FEATURE_COLUMNS + list(TARGET_FILES)
    missing_columns = sorted(set(required_columns).difference(frame.columns))
    if missing_columns:
        raise ValueError(
            f"{dataset_path} is missing required columns: "
            + ", ".join(missing_columns)
        )

    for column in required_columns:
        frame[column] = pd.to_numeric(frame[column], errors="coerce")

    if frame[FEATURE_COLUMNS].isna().any().any():
        raise ValueError(f"{dataset_path} contains missing or nonnumeric model features")

    years = sorted(frame["Year"].dropna().unique())
    if len(years) < 2:
        raise ValueError("At least two years of data are needed for a year-based holdout")

    validation_year = years[-1]
    model_directory = MODEL_ROOT / city
    model_directory.mkdir(parents=True, exist_ok=True)

    for target, (filename, n_estimators, max_depth) in TARGET_FILES.items():
        target_data = frame[FEATURE_COLUMNS + [target]].dropna(subset=[target])
        train_rows = target_data[target_data["Year"] < validation_year]
        validation_rows = target_data[target_data["Year"] == validation_year]
        if train_rows.empty or validation_rows.empty:
            raise ValueError(f"Not enough rows to train and validate the {target} model")

        validation_model = RandomForestRegressor(
            n_estimators=n_estimators,
            max_depth=max_depth,
            random_state=42,
            n_jobs=-1,
        )
        validation_model.fit(train_rows[FEATURE_COLUMNS], train_rows[target])
        validation_predictions = validation_model.predict(
            validation_rows[FEATURE_COLUMNS]
        )
        mae = mean_absolute_error(validation_rows[target], validation_predictions)
        rmse = mean_squared_error(
            validation_rows[target], validation_predictions
        ) ** 0.5

        final_model = RandomForestRegressor(
            n_estimators=n_estimators,
            max_depth=max_depth,
            random_state=42,
            n_jobs=-1,
        )
        final_model.fit(target_data[FEATURE_COLUMNS], target_data[target])

        model_path = model_directory / filename
        with model_path.open("wb") as model_file:
            pickle.dump(final_model, model_file)

        print(
            f"{city} {target}: trained on {len(target_data)} rows; "
            f"validation year {int(validation_year)} MAE={mae:.3f}, "
            f"RMSE={rmse:.3f}; saved {model_path}"
        )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Train and validate AQI models for one city."
    )
    parser.add_argument("--city", choices=SUPPORTED_CITIES, required=True)
    arguments = parser.parse_args()
    train_city_models(arguments.city)


if __name__ == "__main__":
    main()