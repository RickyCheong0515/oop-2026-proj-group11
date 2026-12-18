# Star Defender 星際守衛

**AOOP 第 11 組 · v2.0.0**　用 Python 和 Pygame 製作的單人太空射擊遊戲。閃過環形彈幕，拾取三連發或貫穿雷射，每五波挑戰一艘首領。

[**立即遊玩**](https://rickycheong0515.github.io/oop-2026-proj-group11/)　·　[Windows 安裝版](https://github.com/RickyCheong0515/oop-2026-proj-group11/releases/download/v2.0.0/StarDefender-v2.0.0-win64-setup.exe)　·　[免安裝 ZIP](https://github.com/RickyCheong0515/oop-2026-proj-group11/releases/download/v2.0.0/StarDefender-v2.0.0-win64.zip)　·　[30 秒影片](https://github.com/RickyCheong0515/oop-2026-proj-group11/releases/download/v2.0.0/StarDefender-v2.0.0-demo.mp4)　·　[完整發行頁](https://github.com/RickyCheong0515/oop-2026-proj-group11/releases/tag/v2.0.0)

![第十五波，使用雷射與護盾穿越虛空破壞者的環形彈幕](StarDefender/docs/laser.png)

## 五分鐘期末報告

[下載 PowerPoint 簡報](https://github.com/RickyCheong0515/oop-2026-proj-group11/releases/download/v2.0.0/StarDefender-v2.0-Final.pptx) · [下載逐頁講稿](https://github.com/RickyCheong0515/oop-2026-proj-group11/releases/download/v2.0.0/StarDefender-v2.0-script.txt)

簡報共 7 頁，從版本演進、UML 類別圖與武器策略模式，講到 C++ 碰撞效能測試。每頁的講者備忘稿都附有建議時間。第 7 頁可點選播放內嵌的 30 秒遊戲影片，片長已計入五分鐘。

[線上閱讀講稿](StarDefender/docs/presentation/StarDefender-v2.0-script.txt) · [查看簡報原檔](StarDefender/docs/presentation/StarDefender-v2.0-Final.pptx)

## 開始第一局

按 **1、2、3** 選難度，**Enter** 出擊。用 **WASD 或方向鍵** 移動，**空白鍵** 射擊，**B** 切換自動射擊。按 **H** 在主選單查看教學，**O** 設定，**L** 切換繁中和英文。手機建議橫放，左手控制方向、右手開火。

第一次玩建議選簡單，讓漏掉的敵機飛走，專心找彈幕的空隙。普通和困難會分別扣 5 與 10 HP。三種難度各自保存最佳紀錄。

| 三連發與補給 | 首領戰 |
|---|---|
| ![三連發](StarDefender/docs/gameplay.png) | ![第二階段](StarDefender/docs/boss.png) |

Windows x64 安裝版與免安裝版都包含 Python 和原生碰撞模組。檔案未簽章，請從發行頁核對 SHA-256。免安裝版需完整解壓。網頁版初次載入需連線至 Pygbag CDN。

## 從原始碼啟動

建議使用 Python 3.12。一般遊玩只需 Pygame。

```sh
cd StarDefender
python -m pip install -r requirements.txt
python main.py
```

## 專題導覽

| 想了解的問題 | 從這裡開始 |
|---|---|
| 怎麼操作、轉移最高分？ | [玩家手冊](StarDefender/README.md) |
| 39 個類別如何協作？ | [完整 UML 與五張分圖](StarDefender/docs/UML.md) |
| 一次射擊如何切換武器並計分？ | [120 Hz 模擬、Strategy 與碰撞循序圖](StarDefender/docs/OOP_DESIGN.md) |
| 哪些場合值得用 C++？ | [pybind11 與網格演算法量測](StarDefender/benchmarks/PERFORMANCE.md) |
| 如何測試、編譯及部署？ | [建置手冊](StarDefender/docs/BUILD.md) · [版本歷史](CHANGELOG.md) |
| 如何做期末展示？ | [五分鐘講稿和答辯](StarDefender/docs/DEMO.md) · [下載離線展示頁](https://github.com/RickyCheong0515/oop-2026-proj-group11/releases/download/v2.0.0/StarDefender-v2.0.0-showcase.html) |

畫面由 Pygame 即時繪製，音效由程式合成。錄影與截圖使用預設的戰鬥情境。[字型授權](StarDefender/OFL.txt) · [Windows 套件說明](scripts/NOTICE.txt)
