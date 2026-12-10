import pandas as pd
import requests
import streamlit as st

st.title("🌤️ Прогноз погоды")
st.write("Узнай погоду и получи полезные советы на каждый день!")

CITIES = {
    "Бишкек": (42.87, 74.59),
    "Ош": (40.53, 72.80),
    "Каракол": (42.49, 78.39),
    "Нарын": (41.43, 75.99),
    "Алматы": (43.24, 76.95),
    "Дубай": (25.20, 55.27),
}


@st.cache_data(ttl=1800, show_spinner="Запрашиваю прогноз...")
def get_forecast(lat, lon, days):
    response = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params={
            "latitude": lat,
            "longitude": lon,
            "hourly": "temperature_2m,precipitation",
            "daily": (
                "weather_code,temperature_2m_max,"
                "temperature_2m_min,precipitation_sum,"
                "wind_speed_10m_max"
            ),
            "forecast_days": days,
            "timezone": "auto",
        },
        timeout=10,
    )

    response.raise_for_status()

    data = response.json()

    df = pd.DataFrame(data["hourly"])
    df["time"] = pd.to_datetime(df["time"])

    daily = pd.DataFrame(data["daily"])

    return df, daily


city = st.selectbox("🏙️ Выбери город", list(CITIES))
days = st.slider("📅 Дней прогноза", 1, 7, 3)

try:
    df, daily = get_forecast(*CITIES[city], days)

except requests.RequestException as exc:
    st.error(f"Не удалось получить данные от сервиса: {exc}")
    st.stop()

st.subheader("🌡️ Показатели погоды")

c1, c2, c3, c4 = st.columns(4)

c1.metric("Максимум", f"{daily['temperature_2m_max'].max():.1f} °C")
c2.metric("Минимум", f"{daily['temperature_2m_min'].min():.1f} °C")
c3.metric("Осадки", f"{daily['precipitation_sum'].sum():.1f} мм")
c4.metric("Ветер", f"{daily['wind_speed_10m_max'].max():.1f} км/ч")

st.divider()

st.subheader("💡 Совет на день")

rain = daily["precipitation_sum"].sum()
min_temp = daily["temperature_2m_min"].min()
max_temp = daily["temperature_2m_max"].max()
max_wind = daily["wind_speed_10m_max"].max()

if rain > 0.1:
    st.info("☔ Ожидаются осадки. Не забудь взять зонтик!")

elif max_wind >= 30:
    st.info("🌬️ Сильный ветер. Одевайся потеплее!")

elif min_temp <= 5:
    st.info("🧥 На улице холодно. Не забудь тепло одеться!")

elif max_temp >= 30:
    st.warning("🥵 На улице жарко. Пей больше воды!")

elif min_temp >= 15 and max_temp < 30:
    st.success("☀️ Тёплая погода! Отличный день для прогулки!")

else:
    st.info("🌷 Хорошего дня! Не забудь одеться по погоде!")

st.divider()

st.subheader("📊 Изменение температуры")

st.line_chart(df, x="time", y="temperature_2m")
