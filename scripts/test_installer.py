"""Exercise a fresh install, repair, and uninstall on a disposable Windows runner."""
import os
from pathlib import Path
import subprocess
import sys
from time import monotonic, sleep
from zipfile import ZipFile

from build_installer import PACKAGES, PRODUCTS

SILENT = ["/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART"]


def smoke(product):
    viewer = product == "EZ_VNC-Viewer"
    agent = product == "EZ_VNC-Agent"
    if viewer:
        base = Path(os.environ["LOCALAPPDATA"]) / "Programs/EZ_VNC"
    else:
        base = Path(os.environ["ProgramW6432"]) / "EZ_VNC"
    directory = base / product
    if directory.exists():
        raise RuntimeError(f"Tester requires an empty install location: {directory}")

    setup = PACKAGES / f"{product}-Setup-win-x64.exe"
    executable = directory / f"{product}.exe"
    repeater = directory / "Repeater/repeater.exe"
    repeater_config = repeater.with_name("settings2.txt")
    install = [setup, "/SP-", *SILENT]
    subprocess.run(install, check=True, timeout=180)
    try:
        with ZipFile(PACKAGES / f"{product}-win-x64.zip") as package:
            assert executable.read_bytes() == package.read(f"{product}/{product}.exe")
            if agent:
                repeater_bytes = package.read(f"{product}/Repeater/repeater.exe")
                assert repeater.read_bytes() == repeater_bytes
                assert not repeater_config.exists()
                repeater_config.write_bytes(b"local repeater configuration\n")
        marker = directory / "ez-vnc-installed.ini"
        assert marker.is_file() != viewer
        config = directory / "config.json"
        assert not config.exists()
        config.write_text('{"InstallerTest": true}\n', encoding="utf-8")
        if not viewer:
            subprocess.run([
                "powershell", "-NoProfile", "-Command",
                "$users = 'S-1-5-32-545'; "
                "$acl = Get-Acl -LiteralPath $env:EZ_VNC_TEST_CONFIG; "
                "if ($acl.Access | Where-Object { "
                "$_.IdentityReference.Translate([Security.Principal.SecurityIdentifier]).Value -eq $users "
                "}) { exit 1 }",
            ], env=dict(os.environ, EZ_VNC_TEST_CONFIG=str(config)), check=True, timeout=30)
        data = directory / "Data" / "ui-language.txt"
        data.parent.mkdir(exist_ok=True)
        data.write_text("en\n", encoding="ascii")

        subprocess.run(install, check=True, timeout=180)
        assert config.read_text(encoding="utf-8") == '{"InstallerTest": true}\n'
        assert data.read_text(encoding="ascii") == "en\n"
        if agent:
            assert repeater.read_bytes() == repeater_bytes
            assert repeater_config.read_bytes() == b"local repeater configuration\n"
    finally:
        uninstallers = list(directory.glob("unins*.exe"))
        if len(uninstallers) != 1:
            raise RuntimeError(f"Expected one uninstaller in {directory}")
        subprocess.run([uninstallers[0], *SILENT], check=True, timeout=180)
    deadline = monotonic() + 15
    while executable.exists() and monotonic() < deadline:
        sleep(0.25)
    assert not executable.exists()
    assert not marker.exists()
    assert config.read_text(encoding="utf-8") == '{"InstallerTest": true}\n'
    assert data.read_text(encoding="ascii") == "en\n"
    if agent:
        assert not repeater.exists()
        assert repeater_config.read_bytes() == b"local repeater configuration\n"
    print(f"{product}: installed, repaired, and uninstalled; user settings preserved")


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in PRODUCTS:
        raise SystemExit("Pass exactly one EZ_VNC product name.")
    smoke(sys.argv[1])
