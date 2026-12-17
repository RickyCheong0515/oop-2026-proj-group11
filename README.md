# Star Defender | Python + Pygame + GitHub Pages

AOOP 單人期末專題。此版本可用一般 Python 在電腦執行，也可用 Pygbag 產生網頁版本。
原有 OOP 遊戲架構保留，主迴圈改用 asyncio 以支援瀏覽器。

## 本機執行（一般桌面版）

```powershell
cd StarDefender
python -m pip install -r requirements.txt
python main.py
```

## v1.5

[Combat effects and audio](CHANGELOG.md) | M: sound on/off | V: screen shake on/off

## v1.4

[120 Hz simulation, architecture and stability tests](CHANGELOG.md)

## v1.3 自適應網頁顯示

- 遊戲內部維持 960×640（3:2）的邏輯座標與碰撞判定。
- Canvas 依瀏覽器可用長寬等比例縮放、置中，不拉伸圖像、不裁切。
- 顯示比例 s = min(視窗寬度 / 960, 視窗高度 / 640)。
- 顯示速度 = 原始邏輯速度 × s，例如 s=2 時，玩家 330 邏輯像素/秒會顯示為 660 CSS 像素/秒；移動相同畫面比例的時間不變。
- 使用 CSS 自動響應視窗大小、全螢幕與旋轉，不重新啟動遊戲。長寬比不同時保留背景留白，保持原有難度。
- 桌面版與原本的遊戲規則不變。尚未加入手機觸控按鈕。

## 測試與網頁建置

在專案根目錄執行下列命令。網頁執行時需要連線至 Pygbag CDN。

```powershell
python -m pip install -r StarDefender/requirements.txt -r requirements-web.txt
Push-Location StarDefender
python -m unittest discover -s tests
Pop-Location
python -m unittest discover -s scripts
python scripts/build_web.py
python -m http.server 8000 --directory StarDefender/build/web
```

開啟 http://localhost:8000/ 。按 Enter 開始、WASD 或方向鍵移動、空白鍵射擊、P 或 Esc 暫停、R 重玩。

在 Settings → Pages 選擇 GitHub Actions 可從 main 自動部署。若改用分支部署，請從乾淨的工作副本執行 `python scripts/build_web.py --publish-docs` 並提交 docs，避免封裝本機分數。

[逐檔版本紀錄](CHANGELOG.md) · [遊戲說明](StarDefender/README.md) · [物件導向設計](StarDefender/docs/OOP_DESIGN.md)
