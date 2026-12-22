"""Held-out testing of the AQI models, with a month-average baseline and charts.

Run from the project folder (the one that contains Final_Datasets\\):
    python evaluate_models.py
Outputs go to the evaluation_output folder (CSV tables and PNG charts).

Test design: a time-based split. The models never see the test year.
  Main test : train 2021-2023, test 2024
  Walk-forward checks: train 2021-2022 -> test 2023, train 2021 -> test 2022
"""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

CITIES = {"Delhi": "Final_Datasets/DELHI/final_dataset.csv",
          "Bengaluru": "Final_Datasets/Bengaluru/final_dataset.csv"}
FEATURES = ["Date", "Month", "Year", "Holidays_Count", "Days"]
TARGETS = ["AQI", "PM2.5", "PM10", "NO2", "SO2", "CO", "Ozone"]
# Same settings as train_city_models.py
SETTINGS = {"AQI": dict(n_estimators=300, max_depth=20),
            "PM2.5": dict(n_estimators=100, max_depth=20),
            "CO": dict(n_estimators=200, max_depth=20),
            "PM10": dict(n_estimators=100), "NO2": dict(n_estimators=100),
            "SO2": dict(n_estimators=100), "Ozone": dict(n_estimators=100)}
CAT_EDGES = [0, 50, 100, 200, 300, 400, 10000]   # CPCB AQI categories 1-6
CAT_NAMES = ["Good", "Satisfactory", "Moderate", "Poor", "Very Poor", "Severe"]
OUT = "evaluation_output"
os.makedirs(OUT, exist_ok=True)
COL = {"model": "#2b7a4b", "base": "#c9a227", "actual": "#33475b"}


def fit(train, t):
    return RandomForestRegressor(random_state=42, n_jobs=-1, **SETTINGS[t]).fit(
        train[FEATURES], train[t])


def category(x):
    return np.digitize(x, CAT_EDGES[1:-1], right=True)


rows, preds, importances = [], [], {}
for city, path in CITIES.items():
    d = pd.read_csv(path)
    d.columns = d.columns.str.strip()
    for test_year in (2024, 2023, 2022):
        tr_all, te_all = d[d.Year < test_year], d[d.Year == test_year]
        for t in TARGETS:
            tr, te = tr_all.dropna(subset=[t]), te_all.dropna(subset=[t])
            model = fit(tr, t)
            p = model.predict(te[FEATURES])
            base = te.Month.map(tr.groupby("Month")[t].mean()).to_numpy()
            y = te[t].to_numpy()
            row = dict(City=city, TestYear=test_year, Target=t, N=len(te),
                       Mean_actual=y.mean(),
                       MAE=mean_absolute_error(y, p),
                       RMSE=mean_squared_error(y, p) ** 0.5, R2=r2_score(y, p),
                       Base_MAE=mean_absolute_error(y, base),
                       Base_RMSE=mean_squared_error(y, base) ** 0.5,
                       Base_R2=r2_score(y, base))
            if t == "AQI":
                ca, cp, cb = category(y), category(p), category(base)
                row.update(Cat_exact=(ca == cp).mean(),
                           Cat_within1=(abs(ca - cp) <= 1).mean(),
                           Base_cat_exact=(ca == cb).mean(),
                           Base_cat_within1=(abs(ca - cb) <= 1).mean())
            rows.append(row)
            if test_year == 2024:
                out = te[["Date", "Month", "Year"]].copy()
                out["City"], out["Target"] = city, t
                out["Actual"], out["Predicted"], out["Baseline"] = y, p, base
                preds.append(out)
    # Feature importance of the AQI model trained on 2021-2023
    m = fit(d[d.Year < 2024], "AQI")
    importances[city] = dict(zip(FEATURES, m.feature_importances_))

res = pd.DataFrame(rows)
pr = pd.concat(preds)
pr["Day"] = pd.to_datetime(dict(year=pr.Year, month=pr.Month, day=pr.Date))
res.round(4).to_csv(f"{OUT}/metrics_all.csv", index=False)
pr.to_csv(f"{OUT}/predictions_2024.csv", index=False)
pd.DataFrame(importances).round(4).to_csv(f"{OUT}/aqi_feature_importance.csv")
main = res[res.TestYear == 2024]
main.round(4).to_csv(f"{OUT}/metrics_2024.csv", index=False)

# ---------- Charts ----------
plt.rcParams.update({"font.size": 10, "axes.spines.top": False,
                     "axes.spines.right": False})

# 1. Relative error: model vs month-average baseline (MAE / mean actual)
fig, axes = plt.subplots(1, 2, figsize=(11, 4), sharey=True)
for ax, city in zip(axes, CITIES):
    m = main[main.City == city].set_index("Target").loc[TARGETS]
    x = np.arange(len(TARGETS))
    ax.bar(x - 0.2, 100 * m.MAE / m.Mean_actual, 0.4, label="Random forest", color=COL["model"])
    ax.bar(x + 0.2, 100 * m.Base_MAE / m.Mean_actual, 0.4, label="Month-average baseline", color=COL["base"])
    ax.set_xticks(x, TARGETS)
    ax.set_title(f"{city}, 2024 test year")
    ax.set_ylabel("MAE as % of average value")
axes[0].legend(frameon=False)
fig.tight_layout()
fig.savefig(f"{OUT}/fig1_relative_error.png", dpi=170)
plt.close(fig)

# 2. AQI 2024: actual vs predicted (7-day average)
fig, axes = plt.subplots(2, 1, figsize=(11, 6.5), sharex=True)
for ax, city in zip(axes, CITIES):
    a = pr[(pr.City == city) & (pr.Target == "AQI")].set_index("Day").sort_index()
    ax.plot(a.Actual.rolling(7, min_periods=1).mean(), color=COL["actual"], label="Actual (7-day avg)")
    ax.plot(a.Predicted.rolling(7, min_periods=1).mean(), color=COL["model"], label="Predicted (7-day avg)")
    ax.set_title(f"{city}: AQI during the 2024 test year")
    ax.set_ylabel("AQI")
    ax.legend(frameon=False, loc="lower left")
fig.tight_layout()
fig.savefig(f"{OUT}/fig2_aqi_timeline_2024.png", dpi=170)
plt.close(fig)

# 3. Predicted vs actual scatter
fig, axes = plt.subplots(1, 2, figsize=(10, 4.6))
for ax, city in zip(axes, CITIES):
    a = pr[(pr.City == city) & (pr.Target == "AQI")]
    ax.scatter(a.Actual, a.Predicted, s=10, alpha=0.5, color=COL["model"])
    lim = [0, max(a.Actual.max(), a.Predicted.max()) * 1.05]
    ax.plot(lim, lim, "--", color="grey", lw=1)
    ax.set_xlim(lim)
    ax.set_ylim(lim)
    r2 = main[(main.City == city) & (main.Target == "AQI")].R2.iloc[0]
    ax.set_title(f"{city} (R² = {r2:.2f})")
    ax.set_xlabel("Actual AQI")
    ax.set_ylabel("Predicted AQI")
fig.tight_layout()
fig.savefig(f"{OUT}/fig3_scatter_aqi.png", dpi=170)
plt.close(fig)

# 4. Error distribution
fig, axes = plt.subplots(1, 2, figsize=(10, 4))
for ax, city in zip(axes, CITIES):
    a = pr[(pr.City == city) & (pr.Target == "AQI")]
    e = a.Predicted - a.Actual
    ax.hist(e, bins=30, color=COL["model"], alpha=0.85)
    ax.axvline(0, color="black", lw=1)
    ax.set_title(f"{city}: prediction error (mean {e.mean():+.1f})")
    ax.set_xlabel("Predicted minus actual AQI")
    ax.set_ylabel("Days")
fig.tight_layout()
fig.savefig(f"{OUT}/fig4_error_distribution.png", dpi=170)
plt.close(fig)

# 5. Monthly average AQI, actual vs predicted
fig, axes = plt.subplots(1, 2, figsize=(11, 4), sharey=False)
for ax, city in zip(axes, CITIES):
    a = pr[(pr.City == city) & (pr.Target == "AQI")].groupby("Month")[["Actual", "Predicted"]].mean()
    ax.plot(a.index, a.Actual, marker="o", color=COL["actual"], label="Actual")
    ax.plot(a.index, a.Predicted, marker="o", color=COL["model"], label="Predicted")
    ax.set_xticks(range(1, 13))
    ax.set_title(f"{city}: monthly average AQI, 2024")
    ax.set_xlabel("Month")
    ax.set_ylabel("AQI")
    ax.legend(frameon=False)
fig.tight_layout()
fig.savefig(f"{OUT}/fig5_monthly_aqi_2024.png", dpi=170)
plt.close(fig)

# 6. Walk-forward stability (AQI MAE by test year)
fig, ax = plt.subplots(figsize=(7, 4))
for city, c in zip(CITIES, ["#8a3b3b", COL["model"]]):
    w = res[(res.City == city) & (res.Target == "AQI")].sort_values("TestYear")
    ax.plot(w.TestYear, w.MAE, marker="o", color=c, label=f"{city} model")
    ax.plot(w.TestYear, w.Base_MAE, marker="s", ls="--", color=c, alpha=0.5, label=f"{city} baseline")
ax.set_xticks([2022, 2023, 2024])
ax.set_xlabel("Test year (trained on all earlier years)")
ax.set_ylabel("AQI MAE")
ax.legend(frameon=False, fontsize=8)
fig.tight_layout()
fig.savefig(f"{OUT}/fig6_walk_forward.png", dpi=170)
plt.close(fig)

# 7. Feature importance
fig, axes = plt.subplots(1, 2, figsize=(10, 3.6), sharex=True)
for ax, city in zip(axes, CITIES):
    imp = pd.Series(importances[city]).sort_values()
    ax.barh(imp.index, imp.values, color=COL["model"])
    ax.set_title(f"{city}: what the AQI model relies on")
    ax.set_xlabel("Importance")
fig.tight_layout()
fig.savefig(f"{OUT}/fig7_feature_importance.png", dpi=170)
plt.close(fig)

# 8. AQI category confusion matrices
fig, axes = plt.subplots(1, 2, figsize=(11, 4.6))
for ax, city in zip(axes, CITIES):
    a = pr[(pr.City == city) & (pr.Target == "AQI")]
    cm = pd.crosstab(category(a.Actual), category(a.Predicted)).reindex(
        index=range(6), columns=range(6), fill_value=0)
    ax.imshow(cm.values, cmap="Greens")
    for i in range(6):
        for j in range(6):
            ax.text(j, i, cm.values[i, j], ha="center", va="center", fontsize=8)
    ax.set_xticks(range(6), CAT_NAMES, rotation=40, ha="right", fontsize=8)
    ax.set_yticks(range(6), CAT_NAMES, fontsize=8)
    ax.set_xlabel("Predicted category")
    ax.set_ylabel("Actual category")
    acc = main[(main.City == city) & (main.Target == "AQI")].Cat_exact.iloc[0]
    ax.set_title(f"{city} (correct category {acc:.0%})")
fig.tight_layout()
fig.savefig(f"{OUT}/fig8_category_matrix.png", dpi=170)
plt.close(fig)

pd.set_option("display.width", 200)
print(main[["City", "Target", "N", "MAE", "RMSE", "R2", "Base_MAE", "Base_R2"]].round(3).to_string(index=False))
print(main[main.Target == "AQI"][["City", "Cat_exact", "Cat_within1", "Base_cat_exact", "Base_cat_within1"]].round(3).to_string(index=False))
print(res[res.Target == "AQI"][["City", "TestYear", "N", "MAE", "Base_MAE", "R2"]].round(3).to_string(index=False))
print(pd.DataFrame(importances).round(3))