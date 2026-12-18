# 建置與發行手冊

以下 PowerShell 指令從專案根目錄執行。正式版使用 Windows x64、CPython 3.12.10。請在乾淨的虛擬環境操作。

## 桌面與測試

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r StarDefender/requirements.txt -r requirements-web.txt
Push-Location StarDefender
python -m unittest discover -s tests
python main.py
Pop-Location
python -m unittest discover -s scripts
```

類別異動後執行 `python scripts/generate_uml.py`，新增模組時更新 GROUPS，關係改變時同步調整 EDGES。檢查 git diff 後連同 UML.md 一起提交。

## Windows 發行

安裝 Inno Setup 6，再執行以下命令。若編譯器裝在不同目錄，請替換路徑。

```powershell
python -m pip install -r requirements-windows.txt
python StarDefender/native/build_windows.py
python scripts/build_windows.py dist --iscc "$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe"
Get-FileHash dist/* -Algorithm SHA256
```

原始碼可直接使用 Python 後端。Windows 發行腳本要求原生模組，先以 PyInstaller 建立目錄版，用暫存存檔啟動、繪圖、射擊並驗證 C++ 重疊結果，成功後才封裝。省略 --iscc 只產生 ZIP。免安裝版請完整解壓並保留 _internal。若需重新驗證，在解壓目錄執行下列命令，結束碼應為 0。

```powershell
(Start-Process .\StarDefender.exe -ArgumentList '--smoke-test','--native' -Wait -PassThru).ExitCode
```

正式安裝程式沒有數位簽章。下載後先比對 Release 的 SHA256SUMS.txt。預設安裝於目前使用者的 LocalAppData，從 Windows 已安裝的應用程式移除。使用者紀錄位置見[手冊](../README.md)。

## 網頁與手機驗收

```powershell
python scripts/build_web.py --publish-docs
python -m pip install playwright
python scripts/check_browser.py
python -m http.server 8000 --directory docs
```

需要已安裝 Chrome。開啟 http://localhost:8000/ 檢查教學、音效、全螢幕與旋轉。正式站依賴 Pygbag CDN，離線展示請改用 Windows 版。根目錄 docs 為網頁產物，StarDefender/docs 放技術文件。網頁資源 stardefender.apk 不能作為 Android 安裝包。

[Pages 工作流程](../../.github/workflows/pages.yml) 在 main 建置並部署。發行時核對 settings.VERSION、CHANGELOG 與標籤一致，確認測試、Pages 和附件雜湊，最後公開 Release。若需回復，將已驗證版本的修正提交至 main，保留原標籤並以新修訂版發行。

## 重製展示錄影

```powershell
python -m pip install imageio-ffmpeg==0.8.2
python scripts/capture.py dist
```

輸出 960 × 640、30 FPS、30 秒 MP4 和五張 PNG。使用暫存存檔、預排操作與合成音效，測試特定情境不需修改正式遊戲。

## 離線展示頁

準備 Chrome、Playwright 與上一節的 MP4。從 [Mermaid 11.12.0](https://cdn.jsdelivr.net/npm/mermaid@11.12.0/dist/mermaid.min.js) 取得 mermaid.min.js，置於專案外並依實際位置調整路徑。

```powershell
python -m pip install Markdown==3.11.4 playwright
python scripts/exhibit.py dist ../mermaid.min.js
```

輸出的 showcase.html 已包含圖、影片和講稿。可在瀏覽器直接開啟，列印時只保留數據與講稿。
