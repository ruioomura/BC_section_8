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
# from services.google_search_service import search_google

# if __name__ == "__main__":
#     results = search_google("侍エンジニア ブートキャンプ")
#     for r in results:
#         print(r["title"], "-", r["link"])

# from app.services.google_search_service import search_google

# TEST:４
# results = search_google("侍エンジニア ブートキャンプ")
# for r in results:
#     print(r["title"], "-", r["link"])


# TEST:５



# raw_results = search_google("侍エンジニア ブートキャンプ")
# formatted = format_search_results(raw_results)

# print("整形後の結果:")
# for r in formatted:
#     print(r)

# TEST:６
# from app.services.google_search_service import search_google
# from app.services.response_formatter import format_search_results
# from app.services.search_filter import filter_search_results

# # ステップ①：Googleで検索
# raw_results = search_google("侍エンジニア ブートキャンプ")

# # ステップ②：必要な情報だけに整形
# formatted = format_search_results(raw_results)

# # ステップ③：フィルタリング（タイトルやリンクが欠けていたら除外）
# filtered = filter_search_results(formatted)

# # 結果を表示
# print("✅ フィルタリング後の検索結果:")
# for r in filtered:
#     print(r)

# TEST:７
from app.services.response_formatter import format_search_results
from app.services.search_filter import filter_search_results
from tests.mock_search_data import mock_raw_results

# TEST: 整形処理
formatted = format_search_results(mock_raw_results)

# TEST: フィルタリング処理
filtered = filter_search_results(formatted)

print("✅ フィルタリング後の検索結果:")
for r in filtered:
    print(r)
