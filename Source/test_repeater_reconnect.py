"""Exercise Mode I reconnects through a real Gateway, Agent, and Repeater."""
import argparse
from contextlib import ExitStack
import json
from pathlib import Path
import select
import shutil
import socket
import struct
import subprocess
from tempfile import TemporaryDirectory
from time import monotonic, sleep
from uuid import uuid4


RFB = b"RFB 003.008\n"


def listener(backlog):
    sock = socket.socket()
    sock.bind(("127.0.0.1", 0))
    sock.listen(backlog)
    return sock


def free_port():
    with listener(1) as sock:
        return sock.getsockname()[1]


def exact(sock, size):
    data = bytearray()
    while len(data) < size:
        chunk = sock.recv(size - len(data))
        if not chunk:
            raise AssertionError("Unexpected connection close")
        data.extend(chunk)
    return bytes(data)


def stop(process):
    if process.poll() is None:
        process.terminate()
    process.wait(timeout=10)


def start(stack, directory, name, executable):
    target = directory / name
    shutil.copyfile(executable, target)
    log = stack.enter_context((directory / "test.log").open("wb"))
    process = subprocess.Popen([str(target)], cwd=directory, stdout=log,
                               stderr=subprocess.STDOUT, creationflags=subprocess.CREATE_NO_WINDOW)
    stack.callback(stop, process)
    return process


def wait_for_listener(port, process):
    deadline = monotonic() + 15
    while monotonic() < deadline and process.poll() is None:
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=0.2):
                return
        except OSError:
            sleep(0.05)
    raise AssertionError(f"Listener on port {port} did not start")


def request_target(stack, viewer, target, timeout, host="127.0.0.1"):
    client = stack.enter_context(socket.create_connection(("127.0.0.1", viewer), timeout=timeout))
    assert exact(client, 12) == b"RFB 000.000\n"
    address = f"{host}::{target.getsockname()[1]}".encode("ascii")
    client.sendall(address.ljust(250, b"\0"))
    return client


def exercise(args, work, streaming):
    tunnel_port, viewer_port = free_port(), free_port()
    repeater_port, web_port = free_port(), free_port()
    folders = [work / name for name in ("gateway", "agent", "repeater")]
    for folder in folders:
        folder.mkdir(parents=True)
    gateway, agent, repeater = folders
    common = dict(UseHttp=True, EnableStreaming=streaming, Token=uuid4().hex, TunnelPort=tunnel_port)
    for folder, config in (
        (gateway, dict(common, Role="A", ViewerListenAddress="127.0.0.1", LocalPort=viewer_port)),
        (agent, dict(common, Role="B", AHost="127.0.0.1", CHost="127.0.0.1", CPort=repeater_port)),
    ):
        (folder / "config.json").write_text(json.dumps(config), encoding="utf-8")
    settings = bytearray(3176)
    struct.pack_into("<4i", settings, 0, repeater_port, free_port(), 0, 1)
    struct.pack_into("<i", settings, 3168, web_port)
    settings[32:52] = settings[3104:3124] = uuid4().hex[:20].encode("ascii")
    (repeater / "settings2.txt").write_bytes(settings)

    try:
        with ExitStack() as stack:
            relay = start(stack, repeater, "repeater.exe", args.repeater)
            wait_for_listener(repeater_port, relay)
            a = start(stack, gateway, "VncTunnel.exe", args.tunnel)
            wait_for_listener(tunnel_port, a)
            b = start(stack, agent, "VncTunnel.exe", args.tunnel)
            restarting = stack.enter_context(listener(1))
            healthy = stack.enter_context(listener(1))
            restarting.settimeout(15)
            healthy.settimeout(4)

            first = request_target(stack, viewer_port, restarting, timeout=15)
            server, _ = restarting.accept()
            with server:
                server.sendall(RFB)
                assert exact(first, len(RFB)) == RFB
            assert not first.recv(1), "Viewer did not see the old session close"

            # Fill the loopback SYN backlog so the retry's TCP connect must wait.
            restart_address = restarting.getsockname()
            stack.enter_context(socket.create_connection(restart_address, timeout=1))
            try:
                with socket.create_connection(restart_address, timeout=0.3):
                    raise AssertionError("The restart fixture needs a full TCP backlog")
            except TimeoutError:
                pass
            retry = request_target(stack, viewer_port, restarting, timeout=4)

            new = request_target(stack, viewer_port, healthy, timeout=4, host="localhost")
            peer, _ = healthy.accept()
            with peer:
                peer.settimeout(4)
                peer.sendall(RFB)
                assert exact(new, len(RFB)) == RFB
                new.sendall(b"new session")
                assert exact(peer, len(b"new session")) == b"new session"
            assert not select.select([retry], [], [], 0)[0], "Retry finished before the new session"
            retry.settimeout(12)
            assert not retry.recv(1), "Restarting target did not time out"

            queued, _ = restarting.accept()
            queued.close()
            recovered = request_target(stack, viewer_port, restarting, timeout=4)
            peer, _ = restarting.accept()
            with peer:
                peer.sendall(RFB)
                assert exact(recovered, len(RFB)) == RFB
            assert all(process.poll() is None for process in (a, b, relay))
            log = (agent / "test.log").read_bytes()
            transport = b"WebSocket" if streaming else b"HTTP"
            assert log.count(transport + b" forwarding session") >= 4, log
    except Exception:
        for folder in folders:
            path = folder / "test.log"
            if path.is_file():
                print(f"{folder.name}:\n{path.read_text(encoding='utf-8', errors='replace')[-4000:]}", flush=True)
        raise
    transport = "WebSocket" if streaming else "HTTP polling"
    print(f"PASS ({transport}): new Mode I connection relays traffic while an old destination retries", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tunnel", type=Path, required=True)
    parser.add_argument("--repeater", type=Path, required=True)
    parser.add_argument("--polling", action="store_true", help="Also test HTTP polling")
    args = parser.parse_args()
    with TemporaryDirectory(prefix="ez-vnc-reconnect-") as temp:
        exercise(args, Path(temp) / "streaming", streaming=True)
        if args.polling:
            exercise(args, Path(temp) / "polling", streaming=False)
