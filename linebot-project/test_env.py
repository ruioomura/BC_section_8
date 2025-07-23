# TEST:１　APIキーが読み込めている？import os　
# from dotenv import load_dotenv

# load_dotenv()  # .envファイルを読み込む！

# print("APIキー:", os.getenv("OPENWEATHERMAP_API_KEY"))

import os
from dotenv import load_dotenv
load_dotenv()

# TEST:２.env を読み込む（これはそのまま）
# load_dotenv()

# weather_service を使う！
# from app.services.weather_service import get_weather_info

# TEST:２ 再度実行
# result = get_weather_info("東京")
# # print("天気APIの結果：", result)
# print(get_weather_info("Tokyo"))  # 英語にして試してみて！

# TEST:３
from services.google_search_service import search_google

if __name__ == "__main__":
    results = search_google("Ms.Enginner ブートキャンプ")
    for r in results:
        print(r["title"], "-", r["link"])
