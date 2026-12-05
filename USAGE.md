# EZ_VNC-Agent 啟動器

首次執行 EZ_VNC-Agent.exe 時會自動建立 `config.json`。請填入 Gateway 位址與相同的 Token，並配置本機 Repeater。

下載套件包含修正過的 UltraVNC Repeater。當某台 VNC Server 重啟而使重連暫時等候時，Repeater 會獨立處理其他連線。升級請先停止 Agent 服務，更新 `Repeater/repeater.exe`，保留 `Repeater/settings2.txt`，再啟動服務。

使用 `UseHttp=true` 時，新版 Agent 會在 Gateway 宣告支援時嘗試用原有的 Gateway 埠建立二進位 WebSocket 串流。
舊版 Gateway 或擋下 WebSocket 升級的網路會使用 v7 HTTP 輪詢。若要手動比較，可在 Agent 的 `config.json` 設定 `"EnableStreaming": false` 並重啟服務。
Agent 的 `Logs/VncTunnel.log` 中，`WebSocket forwarding session` 表示該次連線採用串流，`HTTP forwarding session` 表示使用輪詢。

新版 VncTunnel 預設使用 16 個轉送通道，取代舊版固定的 4 個。
可在 config.json 使用 "TunnelWorkers": 16 設定，支援 1 至 16。
目前 VncGateway 與 VncADGateway 每台最多接受 16 個通道；桌面與音訊各占一個。
因此純桌面最多 16 個 Viewer；每個 Viewer 都使用音訊時最多 8 個。
調整後需停止再啟動 Agent 服務。只更新 EZ_VNC-Agent.exe 不會更新隧道程式，請一併更新 VncTunnel.exe。
Viewer 管理器沒有固定四個視窗的上限。
新版隧道原始碼在 Source/Tunnel，並行整合測試在 Source/test_concurrency.py。

控制台為精簡小視窗：左上角標題、中央紅／綠狀態，下方只有「啟動／停止」「刪除服務」「Log」。啟動／停止按鈕依服務狀態自動切換。

直接執行 EZ_VNC-Agent.exe，會顯示 Windows 原生控制台。

- 啟動：自動註冊 VncAgentService；修正服務啟動路徑與「自動啟動」設定，再啟動 Repeater 與 VncTunnel。
- 停止：停止服務，並關閉該服務啟動的 Repeater、VncTunnel 及其子程序。
- 刪除服務：先完成停止與程序清理，再移除 Windows Service；保留資料夾內的程式與設定。
- Log：開啟 Logs，包含 service.log、Repeater.log、VncTunnel.log 與 runtime.json。

服務預設為開機自動啟動，使用 LocalSystem 帳號。關閉 UI 後，服務會持續執行。
服務管理操作需要系統管理員權限，會依 Windows 設定要求 UAC 授權。
搬移資料夾前先停止服務；從新位置執行 EZ_VNC-Agent.exe 並按啟動，即可修正註冊路徑。

EZ_VNC-Agent.exe 由 Rust 編譯，使用靜態 CRT，本身免安裝、不依賴額外 runtime。
請保留完整 VncAgent 資料夾，包含 config.json、VncTunnel.exe 與 Repeater 的程式及設定。
start.cmd 與舊 start-repeater.ps1 也已改為開啟此 UI。

啟動器只管理自己啟動的程序；若原本手動啟動的 Repeater 或隧道占用埠，請先退出它們。
若受管程序異常退出，服務會清理其他受管程序並回報錯誤，可查看日誌後再次按啟動。
目前維持 B 主動透過 HTTP 連到 A，並使用本機 Repeater 轉送；目標允許清單維持停用。

兩邊 EZ_VNC-Agent.exe 使用相同的 Rust 原始碼，位於 Source/Launcher。


## 主機與 Gateway 連接埠

服務停止時可在表單設定「主機」與「Gateway 連接埠」。主機填 Gateway 的 IP 或主機名稱，埠號填 Gateway 的隧道連接埠（預設 `8080`，可填 `1–65535`）。按「啟動」並完成 Windows UAC 授權後，程式會將兩個欄位存入 `config.json` 的 `AHost` 和 `TunnelPort`。


## Log

每個 Log 上限 5 MiB，每類保留 5 份（目前檔加 .1 至 .4 備份），會在服務執行中自動輪替，刪除最舊檔案。適用 service.log、VncTunnel.log，Agent 另含 Repeater.log。已過大的舊檔保留最後 5 MiB，超額數字備份會清理。更換 EZ_VNC-Agent.exe 後重新啟動服務即會套用。
