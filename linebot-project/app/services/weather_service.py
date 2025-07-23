import os
import requests
from dotenv import load_dotenv

load_dotenv()  # .env を読み込む（本番でも必要！）

def get_weather_info(location: str = "東京") -> dict:
    """
    指定した都市の天気情報をOpenWeatherMap APIから取得する関数
    """
    api_key = os.getenv("OPENWEATHERMAP_API_KEY")
    if not api_key:
        return {"error": "APIキーが設定されていません"}

    url = (
        f"https://api.openweathermap.org/data/2.5/weather"
        f"?q={location}&appid={api_key}&units=metric&lang=ja"
    )

    try:
        response = requests.get(url, timeout=5)
        response.raise_for_status()
        data = response.json()

        return {
            "location": location,
            "weather": data["weather"][0]["description"],
            "temperature": f"{data['main']['temp']}℃",
            "humidity": f"{data['main']['humidity']}%",
        }
    except Exception as e:
        return {"error": str(e)}
