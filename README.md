# 趣事頭條新聞｜公開新聞索引

[![健檢狀態](https://github.com/yuyu19761121/havefun-open-news/actions/workflows/audit.yml/badge.svg)](https://github.com/yuyu19761121/havefun-open-news/actions/workflows/audit.yml)

[趣事頭條新聞](https://havefun.buzz/) · [最新 48 小時新聞地圖](https://havefun.buzz/sitemap-hourly-news.xml) · [執行紀錄與下載](https://github.com/yuyu19761121/havefun-open-news/actions)

本專案整理最近 48 小時的公開新聞標題、發布時間與原文網址。內容和更正以原文為準。

## 取得資料

登入 GitHub 後，在 Actions 選擇最近一次成功的執行紀錄，下載 news-audit。每份報告保存 3 天。

| 檔案 | 用途 |
| --- | --- |
| news.json | 按發布時間排序的新聞索引 |
| index.html | 在瀏覽器檢視文章與缺漏項目 |
| checks.json | 按網址查詢檢查時間、分類及缺漏欄位 |
| status.json | 新聞地圖筆數、異常統計及 AI 文字檔可讀性 |

每 15 分鐘排程一次，每輪最多抽查 20 篇未檢查稿件，並複查 4 篇異常稿。時間以 UTC 保存。圖片可能在文章發布後補上。檢查結果不代表搜尋引擎已收錄或 AI 已引用。

## 本機使用

使用 Python 3.11 以上版本執行 `python3 audit.py`，結果寫入 output 目錄。程式只讀取公開網頁，不需要 WordPress 憑證，也不會提交網址或發布社群貼文。
