import pickle
from functools import lru_cache
from pathlib import Path

import pandas as pd

from Python_Programs.holidays_marker import holidays_weekday_marker

def AQI_grade(AQI_Predicted): # Tells us about the grade of AQI given the AQI value

    # All the values are with respect to CPCB
    value = AQI_Predicted.item() if hasattr(AQI_Predicted, "item") else AQI_Predicted
    if 0<=value<=50 :
        return "Good"
    elif 51<=int(value)<=100:
        return "Satisfactory"
    elif 101<=int(value)<=200:
        return "Moderate"
    elif 201<=int(value)<=300:
        return "Poor"
    elif 301<=int(value)<=400:
        return "Very Poor"
    elif 401<=int(value)<=500:
        return "Severe"
    else:
        return "Severe"
# Made By Kunsh Bhatia
AQI_Color_Codes = ["#00E400","#FFFF00","#FF7E00","#FF0000","#8F3F97","#7E0023"]

def color_code_AQI(AQI_Predicted):
    value = AQI_Predicted.item() if hasattr(AQI_Predicted, "item") else AQI_Predicted
    if 0<=int(value)<=50 :
        return AQI_Color_Codes[0]
    elif 51<=int(value)<=100:
        return AQI_Color_Codes[1]
    elif 101<=int(value)<=200:
        return AQI_Color_Codes[2]
    elif 201<=int(value)<=300:
        return AQI_Color_Codes[3]
    elif 301<=int(value)<=400:
        return AQI_Color_Codes[4]
    elif 401<=int(value)<=500:
        return AQI_Color_Codes[5]
    else:
        return AQI_Color_Codes[5]

MODEL_ROOT = Path(__file__).resolve().parents[1] / "Models"
MODEL_FILES = {
    "AQI": "AQI_model.pkl",
    "PM25": "PM2,5_model.pkl",
    "PM10": "PM10_model.pkl",
    "NO2": "NO2_model.pkl",
    "SO2": "SO2_model.pkl",
    "CO": "CO_model.pkl",
    "O3": "Ozone_model.pkl",
}
SUPPORTED_CITIES = ("Delhi", "Bengaluru")


def _model_directory(city):
    candidates = [MODEL_ROOT / city]
    if city == "Delhi":
        candidates.append(MODEL_ROOT)

    for candidate in candidates:
        if all((candidate / filename).is_file() for filename in MODEL_FILES.values()):
            return candidate
    return candidates[0]


def available_cities():
    return [
        city
        for city in SUPPORTED_CITIES
        if all(
            (_model_directory(city) / filename).is_file()
            for filename in MODEL_FILES.values()
        )
    ]


@lru_cache(maxsize=len(SUPPORTED_CITIES))
def _load_city_models(city):
    if city not in SUPPORTED_CITIES:
        raise ValueError(f"Unsupported city: {city}")

    model_directory = _model_directory(city)
    missing_files = [
        filename
        for filename in MODEL_FILES.values()
        if not (model_directory / filename).is_file()
    ]
    if missing_files:
        missing = ", ".join(missing_files)
        raise FileNotFoundError(
            f"Missing {city} model files in {model_directory}: {missing}"
        )

    models = {}
    for name, filename in MODEL_FILES.items():
        with (model_directory / filename).open("rb") as model_file:
            models[name] = pickle.load(model_file)
    return models


def main_function(Day, Month, Year, city="Delhi"):
    models = _load_city_models(city)

    holiday,weekday_info = holidays_weekday_marker(Day,Month,Year,city)


    prediction_features = pd.DataFrame(
        [[Day, Month, Year, holiday, weekday_info]],
        columns=["Date", "Month", "Year", "Holidays_Count", "Days"],
    )
    AQI_Predicted = models["AQI"].predict(prediction_features)
    PM25_Predicted = models["PM25"].predict(prediction_features)
    PM10_Prediction = models["PM10"].predict(prediction_features)
    NO2_Prediction = models["NO2"].predict(prediction_features)
    SO2_Prediction = models["SO2"].predict(prediction_features)
    CO_Prediction = models["CO"].predict(prediction_features)
    O3_Prediction = models["O3"].predict(prediction_features)
    

    return (AQI_Predicted,PM25_Predicted,PM10_Prediction,NO2_Prediction,SO2_Prediction,CO_Prediction,
            O3_Prediction,AQI_grade(AQI_Predicted))

# To call :- AQI,PM25,PM10,NO2,SO2,CO,O3,Grade

Good = [
        "1) Enjoy outdoor activities freely 🌳",
        "2) Keep windows open for fresh air 🌬️",
        "3) Exercise outside as much as you like 🏃",
        "4) No need for masks or air purifiers 😌",
        "5) Maintain greenery around your home 🌏"
    ]
Satisfactory =  [
        "1) Sensitive groups should limit prolonged outdoor exertion 🚶‍♂️",
        "2) Ventilate indoor areas regularly ✨",
        "3) Avoid burning garbage or wood 🔥",
        "4) Stay hydrated and breathe easy 💧",
        "5) Monitor AQI updates if you're asthmatic 📱"
    ]
Moderate = [
        "1) People with asthma should avoid outdoor exercise 😷",
        "2) Use air purifiers indoors if possible 🌫️",
        "3) Avoid heavy traffic areas 🚗",
        "4) Keep kids and elderly indoors during peak hours 🧓👶",
        "5) Consider wearing N95 masks outside 😷"
    ]
Poor =  [
        "1) Limit outdoor activity to the minimum 🚷",
        "2) Avoid morning/evening walks near roads 🚶‍♀️❌",
        "3) Use air purifiers and keep windows shut 🌻",
        "4) Sensitive groups must stay indoors 🏠",
        "5) Consult doctor if breathing discomfort occurs 👨‍⚕️"
    ]
Very_Poor = [
        "1) Avoid all outdoor physical activities 🛑",
        "2) Keep children, elderly, and heart patients strictly indoors 👵👦",
        "3) Use N95 masks and air purifiers compulsorily 😷",
        "4) Refrain from using private vehicles unnecessarily 🚘❌",
        "5) Do not burn garbage or dry leaves 🔥🚫"
    ]
Severe = [
        "1) Everyone must stay indoors as much as possible 🏠⚠️",
        "2) Shut all windows and seal air leaks 🚪🔒",
        "3) Use room air filters and humidifiers 🌫️",
        "4) Avoid physical activities and exertion 💀",
        "5) Seek medical help if you feel breathless 🆘"
    ]


def Precautions(AQI_Predicted):
    value = AQI_Predicted.item() if hasattr(AQI_Predicted, "item") else AQI_Predicted
    if 0<=int(value)<=50 :
        return Good
    elif 51<=int(value)<=100:
        return Satisfactory
    elif 101<=int(value)<=200:
        return Moderate
    elif 201<=int(value)<=300:
        return Poor
    elif 301<=int(value)<=400:
        return Very_Poor
    elif 401<=int(value)<=500:
        return Severe
    else:
        return Severe


# Made By Kunsh Bhatia