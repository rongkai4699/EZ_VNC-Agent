"""Build the patched UltraVNC Mode I Repeater for EZ_VNC-Agent."""

import hashlib
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile


SOURCE = "UltraVNC-1.8.3.4-Repeater-source.zip"
SOURCE_SHA256 = "4c17eac6012923bac8457d8dcd7cc86100dba7cdcc5e43d99859f64826711a7a"
PATCH = "mode1-concurrent-connect.patch"


def build_repeater(inputs, output):
    source = inputs / SOURCE
    if hashlib.sha256(source.read_bytes()).hexdigest() != SOURCE_SHA256:
        raise ValueError(f"SHA-256 mismatch: {source}")
    vswhere = Path(os.environ["ProgramFiles(x86)"]) / "Microsoft Visual Studio/Installer/vswhere.exe"
    msbuild = subprocess.check_output([
        vswhere, "-latest", "-products", "*", "-requires", "Microsoft.VisualStudio.Component.VC.Tools.x86.x64",
        "-find", r"MSBuild\Current\Bin\amd64\MSBuild.exe",
    ], text=True).strip()
    if not msbuild:
        raise FileNotFoundError("Visual Studio 2022 Build Tools with the C++ x64 workload are required.")

    output.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix="ez-vnc-repeater-build-") as temp:
        checkout = Path(temp)
        with ZipFile(source) as archive:
            archive.extractall(checkout)
        subprocess.run(["git", "apply", "--ignore-whitespace", inputs / PATCH], cwd=checkout, check=True)
        subprocess.run([
            msbuild, checkout / "repeater/repeater.vcxproj", "/nologo", "/verbosity:minimal",
            "/p:Configuration=Release", "/p:Platform=x64", "/p:PlatformToolset=v143",
            "/p:PostBuildEventUseInBuild=false", f"/p:OutDir={output}",
        ], check=True)
    executable = output / "repeater.exe"
    if not executable.is_file():
        raise FileNotFoundError(executable)
    return executable


def package_repeater(archive, prefix, inputs, executable):
    archive.write(executable, prefix + "Repeater/repeater.exe")
    notices = prefix + "Licenses/UltraVNC-Repeater/"
    for name in (SOURCE, PATCH, "README.txt"):
        archive.write(inputs / name, notices + name)
    with ZipFile(inputs / SOURCE) as upstream:
        archive.writestr(notices + "LICENSE", upstream.read("LICENSE"))
