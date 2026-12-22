import pickle

with open("Models/CO_model.pkl", "rb") as f:   # rb = read binary
    model = pickle.load(f)

print(type(model).__name__)
print("Trees:", model.n_estimators)
print("Inputs:", model.n_features_in_)
print("Feature importance:", model.feature_importances_)

# day, month, year, holiday, weekday (Monday = 1)
print("Predicted CO:", model.predict([[21, 12, 2026, 0, 1]]))