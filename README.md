<div align="right">
<details>
<summary>Language · 繁體中文</summary>
<a href="README.md">繁體中文</a> · <a href="README.en.md">English</a>
</details>
</div>

# EZ_VNC-Agent

Windows x64 的 VNC 隧道代理。主動連線到 EZ_VNC-Gateway，管理本機 UltraVNC Repeater，並將 Viewer 的連線轉送到目標 VNC Server。

**[下載 Windows 安裝檔](https://github.com/rongkai4699/EZ_VNC-Agent/releases/latest/download/EZ_VNC-Agent-Setup-win-x64.exe)** · [便攜 ZIP](https://github.com/rongkai4699/EZ_VNC-Agent/releases/latest/download/EZ_VNC-Agent-win-x64.zip) · [Releases 與 SHA-256](https://github.com/rongkai4699/EZ_VNC-Agent/releases) · [建置狀態](https://github.com/rongkai4699/EZ_VNC-Agent/actions/workflows/release.yml)

安裝檔需系統管理員權限，並會建立開始功能表捷徑。服務在程式內按「啟動」時才註冊。更新前請先停止服務；若曾註冊服務，解除安裝前請在程式內按「刪除服務」。原安裝資料夾的設定會保留。

![Agent 控制台顯示 Gateway Host、服務狀態與日誌按鈕](docs/screenshots/main-window.jpg)

*畫面使用示範 Gateway 主機名稱。*

表單右上角可選擇 **繁體中文** 或 **English**。預設為繁體中文，切換後會自動儲存並在下次開啟時套用。升級時可保留 `Data/ui-language.txt` 以沿用設定。

## 流量路徑

適用於 IT／OT 網路分區的遠端維護。IT 維護人員可透過核准的防火牆路徑，使用 VNC 檢視或維護 OT 網段的工業電腦、HMI（人機介面）或工程工作站。此圖以 Gateway 位於 IT 端為例，亦可依現場網路規劃部署於工業 DMZ。

~~~mermaid
flowchart LR
    subgraph IT ["IT 網段"]
        Viewer["EZ_VNC-Viewer"] -->|"TCP 5901"| Gateway["EZ_VNC-Gateway"]
    end
    subgraph OT ["OT 網段"]
        Agent["EZ_VNC-Agent"]
        Agent -->|"UltraVNC Mode I Repeater"| Server["VNC Server"]
    end
    Gateway <-->|"HTTP／WebSocket TCP 8080"| Firewall["防火牆"]
    Firewall <--> Agent
~~~

Viewer 連到 Gateway 的 TCP `5901`。Agent 從內網經防火牆主動連到 Gateway 的 TCP `8080`，隧道建立後會雙向傳輸資料。這兩個埠號皆為預設值。Agent 透過本機 UltraVNC Mode I Repeater 連到 Server，桌面預設走 TCP `5900`，EZ_VNC 系統音訊預設走 TCP `5910`。

## 功能

- Agent 主動連到 Gateway，兩端使用相同的隨機 Token。
- 使用 HTTP 模式時，可與支援串流的 Gateway 透過 WebSocket 傳輸，並相容 HTTP 輪詢。
- 透過 Windows 服務管理本機 Repeater 和隧道程序，可在控制台啟動、停止、刪除服務及查看日誌。
- Repeater 的 Mode I 獨立處理各個目標的連線請求。在重啟中的主機仍等候重連時，其他主機的連線可以繼續建立。

## 相容性與音訊

Agent 透過 UltraVNC Repeater 的 Mode I 將 TCP 連線轉送到目標。目標可以是 EZ_VNC-Server 或其他能與 Viewer 協商標準 RFB 和驗證方式的 VNC Server。可用功能取決於連線兩端。 [VNC Server 相容性](https://github.com/rongkai4699/EZ_VNC-Viewer#vnc-server-相容性)

使用 EZ_VNC-Server 與 EZ_VNC-Viewer 時，Agent 可透過同一條 Gateway／Agent 隧道路徑轉送畫面與系統音訊。Repeater 需能連到 Server 的桌面埠（預設 TCP `5900`）和音訊埠（預設 TCP `5910`）。

## 快速部署

1. 解壓縮 ZIP 並執行 `EZ_VNC-Agent.exe`，首次開啟會自動建立 `config.json`。
2. Agent 服務停止時，在表單填入 Gateway 的「主機」與「Gateway 連接埠」（預設 `8080`），並在 `config.json` 填入兩端共用的 `Token`。按「啟動」會儲存主機和埠號。
3. 使用套件隨附的 `Repeater/repeater.exe` 啟用 Mode I，並在當地建立 `Repeater/settings2.txt`。Mode I 接收埠須與 `CPort` 一致。 [UltraVNC 的 Repeater 設定](https://uvnc.com/docs/ultravnc-repeater.html)
4. 執行 `EZ_VNC-Agent.exe`，按下「啟動」，並依 Windows UAC 提示授權。服務和隧道日誌可透過「Log」開啟。

| 設定 | 用途 |
| --- | --- |
| `AHost` | Gateway 的 IP 或主機名稱 |
| `TunnelPort` | Gateway 的 HTTP 入口，範例為 `8080` |
| `CHost`、`CPort` | 本機 Repeater 的接收位置，範例為 `127.0.0.1:5901` |
| `Token` | Gateway 和 Agent 共用的隧道驗證值 |

HTTP 模式適用於受信任的私有網路或 VPN。升級前先停止 Agent 服務，更新程式與 `Repeater/repeater.exe`，保留 `config.json` 和 `Repeater/settings2.txt`，再啟動服務。 [完整操作說明](USAGE.md)

## 本機建置與發佈

需要 Rust stable MSVC、Visual Studio 2022 C++ 工具、Windows SDK、Python 3.11 以上，以及 .NET 9 SDK。

~~~powershell
python scripts/build_release.py
~~~

完成後，Windows x64 ZIP、SHA-256 清單會寫入 `Release/packages/`。推送 `v*` 版本標籤會觸發 GitHub Actions，測試和建置成功後發佈對應的 Release。手動建置的產物可從該次 Actions 的 Artifacts 下載。

服務啟動器位於 [Source/Launcher](Source/Launcher)，隧道位於 [Source/Tunnel](Source/Tunnel)。Tunnel 沿用 .NET 9.0.23。 [.NET 9 支援狀態](https://dotnet.microsoft.com/en-us/download/dotnet/9.0)

## 相關專案

[EZ_VNC-Gateway](https://github.com/rongkai4699/EZ_VNC-Gateway) · [EZ_VNC-Server](https://github.com/rongkai4699/EZ_VNC-Server) · [EZ_VNC-Viewer](https://github.com/rongkai4699/EZ_VNC-Viewer)

## 授權與作者

EZ_VNC 自有程式碼採用 **GNU General Public License v3.0（GPL-3.0-only）**，允許商業使用、修改與再散布。散布時須依 GPL v3 保留版權及授權聲明，並依條款提供對應原始碼。原始專案作者署名為 **rongkai** (`rongkai4699`)。第三方元件依各自的授權條款提供。 [授權全文](LICENSE) · [作者與第三方聲明](NOTICE)

Windows 下載套件包含 `LICENSE`、`NOTICE` 與 `SOURCE-CODE.txt`。隨附的 Repeater 以 UltraVNC 1.8.3.4 原始碼編譯，採用上游 GPL 授權。 [Repeater 原始碼與建置方式](Source/Repeater/README.txt)
