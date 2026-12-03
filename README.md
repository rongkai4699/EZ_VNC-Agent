# VNC123-Agent

Windows x64 的隧道代理，連到 Gateway 並管理 UltraVNC Repeater。

## 編譯 Windows x64 Release

需要 Rust stable MSVC、Visual Studio 2022 C++ 工具、Windows SDK、Python 3.11 以上、.NET 9 SDK。

~~~powershell
python scripts/build_release.py
~~~

程式會執行測試，將 VncAgent-win-x64.zip、SHA256SUMS.txt 及適用的原生來源封存寫入 Release/packages/。Windows x64 壓縮檔和校驗清單可從 [GitHub Releases](https://github.com/s46991555/VNC123-Agent/releases/latest) 下載。推送 v* 標籤時，GitHub Actions 會測試、建置並發佈 Release。手動建置的產物可從該次 Actions 的 Artifacts 下載。

本專案包含 Source/Launcher 與 Source/Tunnel，兩份共用程式碼在 Agent 和 Gateway 庫內皆可獨立建置。Tunnel 沿用 .NET 9.0.23。 [.NET 9 支援狀態](https://dotnet.microsoft.com/en-us/download/dotnet/9.0)

## 部署

解壓縮後，將 config.example.json 複製成 config.json。填入 Gateway 的 AHost 和共用 Token。將 UltraVNC 1.8.3.1 的 x64/repeater.exe 及本機產生的 settings2.txt 放入 Repeater 資料夾。Repeater 的 Mode I 接收埠須和 CPort 相同。最後執行 Start.exe，透過 Windows UAC 註冊服務。 [Repeater 設定](https://uvnc.com/docs/ultravnc-repeater.html)

升級前先停止既有服務或關閉 Viewer，並保留部署電腦上的 config.json、憑證與資料。
