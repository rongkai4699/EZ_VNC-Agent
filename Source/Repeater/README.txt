UltraVNC Repeater in EZ_VNC-Agent

Upstream source: UltraVNC 1.8.3.4, commit 9e0cf622a2fa644a2826e21873b53e4745a6190d
https://github.com/ultravnc/UltraVNC/tree/9e0cf622a2fa644a2826e21873b53e4745a6190d/repeater
The included source ZIP contains the original Repeater subtree and upstream license.
SHA-256: 4c17eac6012923bac8457d8dcd7cc86100dba7cdcc5e43d99859f64826711a7a

EZ_VNC contributors modified Mode I in 2026 to connect to each destination
independently, bound each pending TCP connect, and avoid sharing Mode II
session state. See mode1-concurrent-connect.patch. The changes are distributed
under GPL-3.0-or-later, with existing upstream notices retained in the source.

To build on Windows, extract the source ZIP. From the extracted directory,
run the following in a Visual Studio 2022 developer prompt, with the patch
available at the indicated path:

git apply --ignore-whitespace <path-to-mode1-concurrent-connect.patch>
msbuild repeater/repeater.vcxproj /p:Configuration=Release /p:Platform=x64 /p:PlatformToolset=v143 /p:PostBuildEventUseInBuild=false

The compiled file is repeater/x64/Release/repeater.exe.
