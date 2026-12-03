<div align="right">
<details>
<summary>Language · English</summary>
<a href="README.md">繁體中文</a> · <a href="README.en.md">English</a>
</details>
</div>

# EZ_VNC-Agent

A Windows x64 VNC tunnel agent. It connects outbound to EZ_VNC-Gateway and manages a local UltraVNC 1.8.3.1 Repeater to forward Viewer connections to the target VNC server.

**[Download Windows setup](https://github.com/rongkai4699/EZ_VNC-Agent/releases/latest/download/EZ_VNC-Agent-Setup-win-x64.exe)** · [Portable ZIP](https://github.com/rongkai4699/EZ_VNC-Agent/releases/latest/download/EZ_VNC-Agent-win-x64.zip) · [Releases and SHA-256](https://github.com/rongkai4699/EZ_VNC-Agent/releases) · [Build status](https://github.com/rongkai4699/EZ_VNC-Agent/actions/workflows/release.yml)

Setup requires administrator privileges and adds a Start menu shortcut. Choose Start in the manager to register the service. Stop the service before upgrading. If you registered it, choose Delete service before uninstalling. Setup preserves configuration in the installation directory.

![EZ_VNC-Agent window with the English language option selected](docs/screenshots/main-window.en.jpg)

Choose **繁體中文** or **English** from the top-right menu. Traditional Chinese is the default. Your choice applies immediately and is restored the next time you open the application. Keep `Data/ui-language.txt` when upgrading to retain the setting.

## Connection path

This setup is intended for authorized remote maintenance across segmented IT and OT networks. IT staff can use VNC over an approved firewall path to view or maintain industrial PCs, HMIs, and engineering workstations in the OT network. The diagram shows Gateway on the IT side. It can also be deployed in an industrial DMZ according to the site's network design.

~~~mermaid
flowchart LR
    subgraph IT ["IT network"]
        Viewer["EZ_VNC-Viewer"] -->|"TCP 5901"| Gateway["EZ_VNC-Gateway"]
    end
    subgraph OT ["OT network"]
        Agent["EZ_VNC-Agent"]
        Agent -->|"UltraVNC Mode I Repeater"| Server["VNC Server"]
    end
    Gateway <-->|"HTTP / WebSocket TCP 8080"| Firewall["Firewall"]
    Firewall <--> Agent
~~~

Viewer connects to Gateway on TCP `5901`. Agent initiates an outbound connection through the firewall to Gateway on TCP `8080`. After the tunnel is established, traffic flows in both directions. Both Gateway ports are defaults. Agent reaches Server through the local UltraVNC Mode I Repeater. The default Server ports are TCP `5900` for the desktop and TCP `5910` for EZ_VNC system audio.

## Features

- The Agent connects to the Gateway using a shared random token.
- On compatible Gateways, HTTP mode uses WebSocket streaming with HTTP polling fallback.
- The launcher manages the tunnel and the local UltraVNC Repeater as a Windows service.

## Compatibility and audio

The Agent forwards TCP connections to the target through UltraVNC Repeater Mode I. The target can be EZ_VNC-Server or another VNC server that agrees on standard RFB and authentication with the viewer. Available features depend on both endpoints. [VNC server compatibility](https://github.com/rongkai4699/EZ_VNC-Viewer/blob/main/README.en.md#vnc-server-compatibility)

With EZ_VNC-Server and EZ_VNC-Viewer, the Agent can forward the desktop and system audio over the same Gateway/Agent route. The Repeater must be able to reach the Server's desktop port (TCP `5900` by default) and audio port (TCP `5910` by default).

## Quick start

1. Extract the ZIP and open `EZ_VNC-Agent.exe`. The first launch creates `config.json` automatically.
2. With the Agent service stopped, enter the Gateway **Host** and **Gateway port** (default `8080`). Use the same `Token` on both ends. Choosing **Start** saves the host and port.
3. Place UltraVNC 1.8.3.1's `x64/repeater.exe` and the locally generated `settings2.txt` in `Repeater`. Enable Mode I and match its Viewer port to `CPort`. [UltraVNC Repeater setup](https://uvnc.com/docs/ultravnc-repeater.html)
4. Open `EZ_VNC-Agent.exe`, choose **Start**, and approve the Windows UAC prompt. Choose **Logs** to see service and tunnel logs.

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

[EZ_VNC-Gateway](https://github.com/rongkai4699/EZ_VNC-Gateway) · [EZ_VNC-Server](https://github.com/rongkai4699/EZ_VNC-Server) · [EZ_VNC-Viewer](https://github.com/rongkai4699/EZ_VNC-Viewer)

## License and attribution

EZ_VNC's own code is licensed under the **GNU General Public License, version 3 only (GPL-3.0-only)**. Commercial use, modification, and redistribution are allowed. Preserve the copyright and license notices when redistributing and provide Corresponding Source as required by GPLv3. The original project author is **rongkai** (`rongkai4699`). Third-party components retain their applicable licenses. [License](LICENSE) · [Attribution and third-party notices](NOTICE)

The Windows ZIP includes `LICENSE`, `NOTICE`, and `SOURCE-CODE.txt`. GitHub Releases provide source downloads for the matching version and source archives for the bundled native components. The UltraVNC Repeater used by Agent is available under its upstream license.
