from pathlib import Path

import pandas as pd


DATA_ROOT = Path(__file__).resolve().parent / "Final_Datasets"
CITY_FOLDERS = {
    "Delhi": DATA_ROOT / "DELHI",
    "Bengaluru": DATA_ROOT / "BENGALURU",
}
REQUIRED_COLUMNS = (
    "Date",
    "Month",
    "Year",
    "Holidays_Count",
    "Days",
    "PM2.5",
    "PM10",
    "NO2",
    "SO2",
    "CO",
    "Ozone",
    "AQI",
)


def load_city_dataset(city: str, folder: Path) -> pd.DataFrame | None:
    source_files = sorted(folder.glob("*_Data.csv"))
    if not source_files:
        print(f"Skipping {city}: no *_Data.csv files found in {folder}")
        return None

    yearly_frames = []
    for source_file in source_files:
        frame = pd.read_csv(source_file)
        frame.columns = frame.columns.astype(str).str.strip()

        if frame.columns.duplicated().any():
            duplicates = frame.columns[frame.columns.duplicated()].tolist()
            raise ValueError(f"Duplicate columns after trimming headers in {source_file}: {duplicates}")

        missing_columns = set(REQUIRED_COLUMNS).difference(frame.columns)
        if missing_columns:
            missing = ", ".join(sorted(missing_columns))
            raise ValueError(f"{source_file} is missing required columns: {missing}")

        frame = frame.loc[:, REQUIRED_COLUMNS].copy()
        frame["City"] = city
        yearly_frames.append(frame)

    city_frame = pd.concat(yearly_frames, ignore_index=True)
    city_frame = city_frame.sort_values(
        ["Year", "Month", "Date"], kind="stable", ignore_index=True
    )
    return city_frame


def build_city_datasets() -> dict[str, pd.DataFrame]:
    available_datasets = {}

    for city, folder in CITY_FOLDERS.items():
        city_frame = load_city_dataset(city, folder)
        if city_frame is None:
            continue

        folder.mkdir(parents=True, exist_ok=True)
        output_path = folder / "final_dataset.csv"
        city_frame.to_csv(output_path, index=False)
        available_datasets[city] = city_frame
        print(f"Wrote {len(city_frame)} rows to {output_path}")

    if set(available_datasets) != set(CITY_FOLDERS):
        missing_cities = sorted(set(CITY_FOLDERS).difference(available_datasets))
        print(
            "Combined dataset was not updated; missing yearly data for: "
            + ", ".join(missing_cities)
        )
        return available_datasets

    combined_frame = pd.concat(available_datasets.values(), ignore_index=True)
    combined_path = DATA_ROOT / "final_dataset.csv"
    combined_frame.to_csv(combined_path, index=False)
    print(f"Wrote {len(combined_frame)} rows to {combined_path}")
    return available_datasets


if __name__ == "__main__":
    build_city_datasets()