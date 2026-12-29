"""把 allure-results 裡的 Trello key / token 換成 ***，之後才能產生並上傳報告。

為什麼需要：API 連線失敗時，錯誤訊息會印出含 key、token 的完整網址，並寫進 allure-results。
GitHub 只會自動遮住執行畫面上的 Secrets，不會遮住我們上傳的檔案，所以要自己處理。

用法：python .github/scripts/mask_report.py allure-results
"""
import os
import sys
from pathlib import Path
from urllib.parse import quote

SECRET_NAMES = ("TRELLO_API_KEY", "TRELLO_TOKEN")


def main():
    results_dir = Path(sys.argv[1])
    if not results_dir.is_dir():
        sys.exit(f"找不到測試結果資料夾：{results_dir}")

    secrets = set()
    for name in SECRET_NAMES:
        value = os.environ.get(name, "").strip()
        if not value:
            sys.exit(f"沒有拿到 {name}，無法遮蔽，停止產生報告")
        # 網址裡的特殊符號會被編碼，所以原本的樣子和編碼後的樣子都要遮
        secrets.update({value.encode(), quote(value, safe="").encode()})

    masked_files = 0
    for path in results_dir.rglob("*"):
        if not path.is_file():
            continue
        original = path.read_bytes()
        content = original
        for secret in sorted(secrets, key=len, reverse=True):
            content = content.replace(secret, b"***")
        if content != original:
            path.write_bytes(content)
            masked_files += 1

    print(f"遮蔽完成，共處理 {masked_files} 個檔案")


if __name__ == "__main__":
    main()
