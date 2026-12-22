import streamlit as st
from Python_Programs.backend_processing import (
    available_cities,
    main_function,
    color_code_AQI,
    Precautions,
)
from Python_Programs.AQI_Calc_Using_Params import AQI_Using_Params
import datetime

st.set_page_config(
    page_icon="🌇",
    page_title="AQI Predictor",
    layout="wide",
)

dark_theme = st.toggle("🌙 Dark theme", value=False, key="dark_theme")

st.markdown(
    """
    <style>
    :root {
        --aqi-primary: #087f8c;
        --aqi-primary-dark: #075c64;
        --aqi-accent: #28b487;
        --aqi-ink: #17323a;
        --aqi-muted: #5f747b;
        --aqi-card: rgba(255, 255, 255, 0.94);
        --aqi-border: rgba(8, 127, 140, 0.14);
        --aqi-background: #f4f8f7;
        --aqi-hero-start: #d9f1ef;
        --aqi-hero-end: #eefaf5;
        --aqi-list-background: #f2f8f6;
        --aqi-date-color: #5142b8;
        --aqi-shadow: rgba(23, 50, 58, 0.10);
        --aqi-expander-background: rgba(255, 255, 255, 0.78);
    }

    [data-testid="stAppViewContainer"] {
        background:
            radial-gradient(circle at 92% 5%, rgba(40, 180, 135, 0.16), transparent 29%),
            radial-gradient(circle at 8% 26%, rgba(8, 127, 140, 0.12), transparent 24%),
            var(--aqi-background);
    }

    section.main > div {
        max-width: 1180px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    [data-testid="stForm"] {
        background: var(--aqi-card);
        border: 1px solid var(--aqi-border);
        border-radius: 18px;
        padding: 1.25rem;
        box-shadow: 0 10px 30px rgba(23, 50, 58, 0.08);
    }

    [data-testid="stFormSubmitButton"] button,
    [data-testid="stBaseButton-secondary"] {
        background: linear-gradient(135deg, var(--aqi-primary), var(--aqi-accent));
        color: #ffffff;
        border: none;
        border-radius: 12px;
        font-weight: 700;
        padding: 0.55rem 1.4rem;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }

    [data-testid="stFormSubmitButton"] button:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 18px rgba(8, 127, 140, 0.24);
    }

    .app-hero,
    .result-card,
    .overall-card,
    .precaution-card,
    .info-card {
        box-sizing: border-box;
        border: 1px solid var(--aqi-border);
        border-radius: 22px;
        box-shadow: 0 12px 34px var(--aqi-shadow);
    }

    .app-hero {
        margin: 0.75rem 0 1.25rem;
        padding: 2.15rem 1.5rem;
        text-align: center;
        background: linear-gradient(135deg, var(--aqi-hero-start), var(--aqi-hero-end));
    }

    .app-hero h1 {
        margin: 0;
        color: var(--aqi-primary-dark);
        font-size: clamp(2rem, 4vw, 3rem);
        line-height: 1.15;
        letter-spacing: -0.035em;
    }

    .result-card,
    .overall-card,
    .precaution-card {
        margin-top: 1.25rem;
        padding: 1.75rem;
        text-align: center;
        background: var(--aqi-card);
    }

    .result-label,
    .overall-label {
        color: var(--aqi-muted);
        font-size: 1rem;
        font-weight: 700;
        letter-spacing: 0.08em;
        text-transform: uppercase;
    }

    .result-date {
        margin-top: 0.35rem;
        color: var(--aqi-date-color);
        font-size: 1.25rem;
        font-weight: 700;
    }

    .result-value,
    .overall-value {
        margin-top: 0.85rem;
        color: var(--value-color, var(--aqi-primary));
        font-size: clamp(2.2rem, 6vw, 3.6rem);
        font-weight: 800;
        line-height: 1.1;
    }

    .info-card {
        min-height: 210px;
        margin: 0.35rem 0 0.75rem;
        padding: 1.35rem 1rem;
        text-align: center;
        background: var(--aqi-card);
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }

    .info-card:hover {
        transform: translateY(-4px);
        box-shadow: 0 16px 38px rgba(23, 50, 58, 0.14);
    }

    .info-icon {
        font-size: 2.15rem;
    }

    .info-title {
        margin-top: 0.35rem;
        color: var(--aqi-ink);
        font-size: 1.25rem;
        font-weight: 750;
    }

    .info-value {
        margin-top: 0.6rem;
        color: var(--value-color, var(--aqi-primary));
        font-size: 1.45rem;
        font-weight: 800;
        overflow-wrap: anywhere;
    }

    .info-unit {
        margin-top: 0.35rem;
        color: var(--aqi-muted);
        font-size: 0.85rem;
        font-weight: 600;
    }

    .precaution-card {
        text-align: left;
    }

    .precaution-title {
        margin: 0 0 1rem;
        color: var(--aqi-primary-dark);
        font-size: 1.55rem;
        font-weight: 800;
        text-align: center;
    }

    .precaution-list {
        display: grid;
        gap: 0.65rem;
        margin: 0;
        padding: 0;
        list-style: none;
    }

    .precaution-list li {
        padding: 0.85rem 1rem;
        border-left: 4px solid var(--aqi-accent);
        border-radius: 10px;
        background: var(--aqi-list-background);
        color: var(--aqi-ink);
        line-height: 1.45;
    }

    .app-footer {
        margin-top: 2.25rem;
        padding-top: 1.25rem;
        border-top: 1px solid var(--aqi-border);
        color: var(--aqi-muted);
        font-size: 0.88rem;
        line-height: 1.5;
        text-align: center;
    }

    [data-testid="stExpander"] {
        border: 1px solid var(--aqi-border);
        border-radius: 14px;
        background: var(--aqi-expander-background);
    }

    @media (max-width: 768px) {
        section.main > div {
            padding-top: 1rem;
        }

        .app-hero,
        .result-card,
        .overall-card,
        .precaution-card {
            padding: 1.25rem;
            border-radius: 17px;
        }

        .info-card {
            min-height: auto;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

if dark_theme:
    st.markdown(
        """
        <style>
        :root {
            --aqi-primary: #66d8d2;
            --aqi-primary-dark: #9cebe6;
            --aqi-accent: #67e6b5;
            --aqi-ink: #edf8f7;
            --aqi-muted: #a8bcbd;
            --aqi-card: rgba(20, 35, 41, 0.96);
            --aqi-border: rgba(102, 216, 210, 0.22);
            --aqi-background: #091519;
            --aqi-hero-start: #12353a;
            --aqi-hero-end: #183932;
            --aqi-list-background: #1b3035;
            --aqi-date-color: #c4bbff;
            --aqi-shadow: rgba(0, 0, 0, 0.34);
            --aqi-expander-background: rgba(20, 35, 41, 0.92);
        }

        [data-testid="stAppViewContainer"] {
            background:
                radial-gradient(circle at 92% 5%, rgba(103, 230, 181, 0.14), transparent 30%),
                radial-gradient(circle at 8% 26%, rgba(102, 216, 210, 0.12), transparent 25%),
                var(--aqi-background);
        }

        [data-testid="stHeader"] {
            background: transparent;
        }

        [data-testid="stMarkdownContainer"] p,
        [data-testid="stMarkdownContainer"] li,
        [data-testid="stWidgetLabel"] p,
        [data-testid="stWidgetLabel"] label {
            color: var(--aqi-ink) !important;
        }

        [data-testid="stForm"],
        [data-testid="stExpander"] {
            box-shadow: 0 12px 34px var(--aqi-shadow);
        }

        [data-testid="stSelectbox"] [data-baseweb="select"] > div,
        [data-testid="stDateInput"] input {
            background-color: #142329 !important;
            color: var(--aqi-ink) !important;
            border-color: var(--aqi-border) !important;
        }

        [data-testid="stSelectbox"] [data-baseweb="select"] svg,
        [data-testid="stDateInput"] svg {
            fill: var(--aqi-muted) !important;
        }

        [data-testid="stCheckbox"] label,
        [data-testid="stCheckbox"] p {
            color: var(--aqi-ink) !important;
        }

        [data-testid="stExpander"] summary {
            color: var(--aqi-ink) !important;
        }

        .info-card:hover {
            box-shadow: 0 18px 42px var(--aqi-shadow);
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

supported_cities = available_cities()
if not supported_cities:
    st.error("No complete city model sets were found in the Models folder.")
    st.stop()

selected_city = st.selectbox("City", supported_cities)
if "Bengaluru" not in supported_cities:
    st.caption("Bengaluru predictions will be available after its trained models are added.")

# Made By Kunsh Bhatia
st.markdown(f"""
    <div class="app-hero">
        <h1>{selected_city} Air Quality Predictor 🌍</h1>
    </div>
""", unsafe_allow_html=True)
st.write("")
with st.form("AQI Prediction"):
    selected_date = st.date_input("Choose a date", value=datetime.date.today(), format="DD/MM/YYYY")
    Date = selected_date.day
    Month = selected_date.month
    Year = selected_date.year

    submitted = st.form_submit_button("Submit")

if submitted:
    AQI, PM25, PM10, NO2, SO2, CO, O3, Grade = main_function(
        Date, Month, Year, selected_city
    )

    AQI_Param,color_code_params = AQI_Using_Params(
        Date, Month, Year, selected_city
    )

    # Ranging the values using their respective Mean Absolute Error(s)
    final_AQI = f"{(AQI_Param)} - {int(AQI[0])}"
    final_PM25 = f"{max(0, round(PM25[0] - 23.14, 2))} - {round(PM25[0] + 23.14, 2)}"
    final_PM10 = f"{max(0, round(PM10[0] - 51.40, 2))} - {round(PM10[0] + 51.40, 2)}"
    final_NO2 = f"{max(0, round(NO2[0] - 9.55, 2))} - {round(NO2[0] + 9.55, 2)}"
    final_SO2 = f"{max(0, round(SO2[0] - 10, 2))} - {round(SO2[0] + 10, 2)}"
    final_CO = f"{max(0, round(CO[0] - 0.25, 2))} - {round(CO[0] + 0.25, 2)}"
    final_O3 = f"{max(0, round(O3[0] - 18, 2))} - {round(O3[0] + 18, 2)}"
    AQI_Color_Codes = color_code_AQI(AQI)
    Precaution = Precautions(AQI)
# Made By Kunsh Bhatia
    def info_card(title, value, icon, unit="",color_code="#0072C6"):
        st.markdown(f"""
            <div class="info-card" style="--value-color: {color_code};">
                <div class="info-icon">{icon}</div>
                <div class="info-title">{title}</div>
                <div class="info-value">{value}</div>
                <div class="info-unit">{unit}</div>
            </div>
        """, unsafe_allow_html=True)

    st.markdown(f"""
        <div class="result-card" style="--value-color: {AQI_Color_Codes};">
            <div class="result-label">Predicted AQI For</div>
            <div class="result-date">{Date}/{Month}/{Year}</div>
            <div class="result-value">{final_AQI}</div>
        </div>
        """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3)
    with col1:
        info_card("PM 2.5", final_PM25, "🌫️", "µg/m^3",color_code_params[0])
    with col2: # Made By Kunsh Bhatia
        info_card("PM 10", final_PM10, "🏭", "µg/m^3",color_code_params[1])
    with col3:
        info_card("NO2", final_NO2, "🚗", "µg/m^3",color_code_params[2])

    col4, col5, col6 = st.columns(3)
    with col4:
        info_card("SO2", final_SO2, "🔋", "µg/m^3",color_code_params[3])
    with col5:
        info_card("CO", final_CO, "♨️", "mg/m^3",color_code_params[4])
    with col6:
        info_card("Ozone", final_O3, "🌐", "µg/m^3",color_code_params[5])

    st.markdown(f"""
        <div class="overall-card" style="--value-color: {AQI_Color_Codes};">
            <div class="overall-label">Overall Air Quality</div>
            <div class="overall-value">{Grade}</div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown(f"""
        <div class="precaution-card">
            <div class="precaution-title">PRECAUTIONS ⛅</div>
            <ul class="precaution-list">
                <li>{Precaution[0]}</li>
                <li>{Precaution[1]}</li>
                <li>{Precaution[2]}</li>
                <li>{Precaution[3]}</li>
                <li>{Precaution[4]}</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
    # Made By Kunsh Bhatia
    st.write("")
    with st.expander("📄 Which Dataset is used to train the model?"):
        st.markdown("""
            You may find all the files of the dataset used to train the model below :-

            - https://www.kaggle.com/datasets/kunshbhatia/delhi-air-quality-dataset
            - The above mentioned dataset is taken from CPCB's official website .
        """)
    with st.expander("📄 Terms & Conditions "):
        st.markdown("""
            Last updated: July 25, 2025
            - **Informational Use Only :** This model is for educational and informational purposes only , NOT for medical or emergency decisions.
            - **No Real-Time Guarantee:** Predictions are based on past data (2021-2024) and may not match official real time AQI reports.
            - **No Liability:** The developer is not responsible for any actions taken based on the model's output.
            - **Data Source:** Dataset(s) are sourced from publicly available platforms like CPCB,SBCB etc.
            - **Ownership:** All code and logic are original. Reuse or distribution without permission is prohibited ⚠️.
        """)

st.markdown("""
    <div class="app-footer">
        Disclaimer: The data is taken from CPCB's official website and the model
        is trained using DTU and Bawana's dataset(s).
    </div>
""", unsafe_allow_html=True)


