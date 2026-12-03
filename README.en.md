<div align="right">
<details>
<summary>Language · English</summary>
<a href="README.md">繁體中文</a> · <a href="README.en.md">English</a>
</details>
</div>

# VNC123-Agent

A Windows x64 VNC tunnel agent that connects to the Gateway and relays traffic to a VNC Server through a local UltraVNC Repeater.

**[Download Windows x64](https://github.com/s46991555/VNC123-Agent/releases/latest/download/VNC123-Agent-win-x64.zip)** · [Releases and SHA-256](https://github.com/s46991555/VNC123-Agent/releases) · [Build status](https://github.com/s46991555/VNC123-Agent/actions/workflows/release.yml)

![VNC123-Agent window with the English language option selected](docs/screenshots/main-window.en.jpg)

Choose **繁體中文** or **English** from the top-right menu. Traditional Chinese is the default. Your choice applies immediately and is restored the next time you open the application. Keep `Data/ui-language.txt` when upgrading to retain the setting.

## Features

- The Agent connects to the Gateway using a shared random token.
- On compatible Gateways, HTTP mode uses WebSocket streaming with HTTP polling fallback.
- The launcher manages the tunnel and the local UltraVNC Repeater as a Windows service.

## Quick start

1. Extract the ZIP and open `VNC123-Agent.exe`. The first launch creates `config.json` automatically.
2. Set `AHost` to the Gateway address or hostname. Use the same `Token` on the Gateway and the Agent. Change the Host in the launcher while the service is stopped.
3. Place UltraVNC 1.8.3.1's `x64/repeater.exe` and the locally generated `settings2.txt` in `Repeater`. Enable Mode I and match its Viewer port to `CPort`. [UltraVNC Repeater setup](https://uvnc.com/docs/ultravnc-repeater.html)
4. Open `VNC123-Agent.exe`, choose **Start**, and approve the Windows UAC prompt. Choose **Logs** to see service and tunnel logs.

| Setting | Purpose |
| --- | --- |
| `AHost` | Gateway IP address or hostname |
| `TunnelPort` | Gateway HTTP port, `8080` in the example |
| `CHost` and `CPort` | Local Repeater listener, `127.0.0.1:5901` in the example |
| `Token` | Shared tunnel authentication value |

Use HTTP mode on a trusted private network or VPN. Before upgrading, stop the service and retain your local deployment settings and Repeater files. See [USAGE.md](USAGE.md) for detailed instructions in Traditional Chinese.

## Build and release

Requires the stable Rust MSVC toolchain, Visual Studio 2022 C++ tools, the Windows SDK, Python 3.11 or later, and the .NET 9 SDK.

~~~powershell
python scripts/build_release.py
~~~

The Windows x64 ZIP, SHA-256 manifest are written to `Release/packages/`. Pushing a `v*` tag triggers GitHub Actions to test, build, and publish a release. Manually started builds are available as Actions artifacts.

The service launcher is in [Source/Launcher](Source/Launcher); the tunnel is in [Source/Tunnel](Source/Tunnel). The tunnel targets .NET 9.0.23. [.NET 9 support status](https://dotnet.microsoft.com/en-us/download/dotnet/9.0)

## Related projects

[VNC123-Gateway](https://github.com/s46991555/VNC123-Gateway) · [VNC123-Server](https://github.com/s46991555/VNC123-Server) · [VNC123-Viewer](https://github.com/s46991555/VNC123-Viewer)
