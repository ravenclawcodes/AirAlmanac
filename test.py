import pandas as pd

for city, path in [("Bengaluru", "Final_Datasets/Bengaluru/final_dataset.csv"),
                   ("Delhi", "Final_Datasets/DELHI/final_dataset.csv")]:
    d = pd.read_csv(path)
    train, test = d[d.Year < 2024], d[d.Year == 2024]
    print(city)
    for t in ["AQI", "PM2.5", "PM10", "NO2", "SO2", "CO", "Ozone"]:
        pred = test["Month"].map(train.groupby("Month")[t].mean())
        print("  ", t, round((test[t] - pred).abs().mean(), 3))