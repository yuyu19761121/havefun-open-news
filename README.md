# 趣事頭條新聞｜公開新聞索引

**[開啟分類新聞入口](https://yuyu19761121.github.io/havefun-open-news/)**　·　[原始報導](https://havefun.buzz/)　·　[部署紀錄](https://github.com/yuyu19761121/havefun-open-news/actions/workflows/pages.yml)

每 15 分鐘排程重建近 48 小時的公開新聞索引。實際更新時間請看入口頁。標題及分類取自趣事頭條新聞，內容與更正以原文為準。資料會隨時間移出，請勿當作永久歷史檔案。

## 公開下載

[新聞 JSON](https://yuyu19761121.github.io/havefun-open-news/news.json) · [分類目錄](https://yuyu19761121.github.io/havefun-open-news/categories.json) · [全部 CSV](https://yuyu19761121.github.io/havefun-open-news/news.csv) · [最新 60 篇 RSS](https://yuyu19761121.github.io/havefun-open-news/news.xml)

各分類網頁都提供專屬 RSS 和 JSON。以原文網址作為文章識別碼。台灣時間包含 +08:00 時區。

## 社群分發來源

下列訂閱檔包含標題、文章識別碼、時間、分類及附有 UTM 的連結。訂閱工具應記錄已發送的文章識別碼，第一次同步先建立基準，避免回送舊稿。訂閱檔不會直接在社群帳號發文。

平台 | 文案資料 | 訂閱
---|---|---
Threads | [JSON](https://yuyu19761121.github.io/havefun-open-news/threads.json) | [RSS](https://yuyu19761121.github.io/havefun-open-news/threads.xml)
X | [JSON](https://yuyu19761121.github.io/havefun-open-news/x.json) | [RSS](https://yuyu19761121.github.io/havefun-open-news/x.xml)
Telegram | [JSON](https://yuyu19761121.github.io/havefun-open-news/telegram.json) | [RSS](https://yuyu19761121.github.io/havefun-open-news/telegram.xml)
Bluesky | [JSON](https://yuyu19761121.github.io/havefun-open-news/bluesky.json) | [RSS](https://yuyu19761121.github.io/havefun-open-news/bluesky.xml)
Mastodon | [JSON](https://yuyu19761121.github.io/havefun-open-news/mastodon.json) | [RSS](https://yuyu19761121.github.io/havefun-open-news/mastodon.xml)

## 健檢

[健檢執行紀錄](https://github.com/yuyu19761121/havefun-open-news/actions/workflows/audit.yml) 中的 news-audit 保存 3 天。下載解壓縮後可用 index.html 查看異常，checks.json 對應文章檢查項目，status.json 列出總數與文字檔檢查。每輪最多抽查 20 篇未檢查稿件，複查 4 篇異常稿。通過健檢不代表搜尋引擎收錄。

使用 Python 3.11 以上版本執行 `python3 build_pages.py` 或 `python3 audit.py`，分別產生 public 或 output 目錄。只讀取公開頁面，不需站台密碼。
