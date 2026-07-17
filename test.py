# =====================================================================
#  test_any.py (リストなし・完全自動インポートのテスト)
# =====================================================================
print("🔥 1. リスト未登録の 'colorama' をインポートしてみるよ...")
try:
    import colorama
    colorama.init()
    print(f"{colorama.Fore.GREEN}🎉【自動インポート大成功！】緑色の文字で表示中！{colorama.Style.RESET_ALL}")
    print(f"ロード元: {colorama.__file__}")
except Exception as e:
    print(f"❌ 失敗: {e}")

print("\n🔥 2. ローカルに絶対にないはずのパッケージ 'requests' はどうかな...？")
try:
    import requests
    print("✨requests もメモリロード成功！Yahooのステータスコードを取ってみるよ...")
    r = requests.get("https://www.yahoo.co.jp")
    print(f"👉 HTTPステータス: {r.status_code} (接続成功！)")
    print(f"ロード元: {requests.__file__}")
except Exception as e:
    print(f"❌ 失敗: {e}")
