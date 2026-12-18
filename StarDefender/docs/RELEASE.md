**星際守衛 v2.0.0**　[網頁直接玩](https://rickycheong0515.github.io/oop-2026-proj-group11/) · [玩家手冊](https://github.com/RickyCheong0515/oop-2026-proj-group11/blob/v2.0.0/StarDefender/README.md) · [完整 UML](https://github.com/RickyCheong0515/oop-2026-proj-group11/blob/v2.0.0/StarDefender/docs/UML.md)

選好難度後按 Enter，方向鍵移動、空白鍵射擊，B 開啟自動射擊。每五波挑戰一艘首領。支援繁中與英文、手機觸控、分難度最高分與本機設定。

### 五分鐘期末報告

[下載 PowerPoint 簡報](https://github.com/RickyCheong0515/oop-2026-proj-group11/releases/download/v2.0.0/StarDefender-v2.0-Final.pptx) · [下載逐頁講稿](https://github.com/RickyCheong0515/oop-2026-proj-group11/releases/download/v2.0.0/StarDefender-v2.0-script.txt)

簡報共 7 頁，從版本演進、UML 類別圖與武器策略模式，講到 C++ 碰撞效能測試。每頁的講者備忘稿都附有建議時間。第 7 頁可點選播放內嵌的 30 秒遊戲影片，片長已計入五分鐘。

### 如何選擇附件

| 檔名結尾 | 用途 |
|---|---|
| win64-setup.exe | Windows x64 目前使用者安裝版，含開始功能表捷徑 |
| win64.zip | 完整解壓後執行 StarDefender.exe，無需安裝 Python |
| showcase.html | 下載後用 Chrome 離線開啟，內含影片、6 張 UML、量測、講稿和答辯 |
| demo.mp4 | 30 秒有聲遊戲錄影，以預設波次、裝備與首領血量展示戰鬥 |
| SHA256SUMS.txt | 用 PowerShell 的 Get-FileHash 比對上列四個原始附件 |

兩個 Windows 版本都內含 C++ 碰撞模組，未加數位簽章。共用 %LOCALAPPDATA%\StarDefender\data，不會自動匯入原始碼版的紀錄。網頁使用瀏覽器儲存空間，首次載入需要網路。原始碼可下載下方 Source code。

[技術與建置文件](https://github.com/RickyCheong0515/oop-2026-proj-group11/blob/v2.0.0/StarDefender/docs/BUILD.md) · [版本演進](https://github.com/RickyCheong0515/oop-2026-proj-group11/blob/v2.0.0/CHANGELOG.md)

### 期末報告附件 SHA-256

```text
f96278466038d948efcdb2fe94378c8865bbf198fa1a1bb3a398f62c2a1cdf70  StarDefender-v2.0-Final.pptx
b67ad3a14361324a74719998fc28148be6bd5c251e366dd78efc55bf60e27bc3  StarDefender-v2.0-script.txt
```
