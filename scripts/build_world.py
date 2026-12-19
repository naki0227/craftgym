"""Build a standalone world using an official local 1.21.1 server JAR.

The jar is only a development tool. It is never included in the output.
"""

import argparse
import hashlib
import json
import queue
import shutil
import subprocess
import threading
import time
import zipfile
from pathlib import Path

from craftgym.build import build
from craftgym.courses import COURSES
from craftgym.versions import DEFAULT, TARGETS, Target


def await_line(lines: queue.Queue[str], pattern: str, timeout: float = 120) -> str:
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        try:
            line = lines.get(timeout=min(1, max(0.01, end - time.monotonic())))
        except queue.Empty:
            continue
        if pattern in line:
            return line
    raise TimeoutError(f"Server did not report {pattern!r}")


def generate(jar: Path, work: Path, destination: Path, target: Target = DEFAULT) -> None:
    if hashlib.sha1(jar.read_bytes()).hexdigest() != target.server_sha1:
        raise ValueError(f"Unexpected server JAR for Minecraft {target.version}")
    if work.exists():
        raise FileExistsError(f"Use an empty build directory: {work}")
    work.mkdir(parents=True)
    world = work / "CraftGym"
    build(world / "datapacks/craftgym", target)
    generator = {
        "layers": [{"block": "minecraft:bedrock", "height": 1}],
        "biome": "minecraft:plains",
        "structure_overrides": [],
    }
    props = {
        "level-name": "CraftGym",
        "level-type": "minecraft:flat",
        "generator-settings": json.dumps(generator, separators=(",", ":")),
        "generate-structures": "false",
        "initial-enabled-packs": "vanilla,file/craftgym",
        "online-mode": "true",
        "server-ip": "127.0.0.1",
        "server-port": "25567",
        "enable-status": "false",
        "view-distance": "3",
        "simulation-distance": "3",
        "spawn-protection": "0",
        "difficulty": "peaceful",
        "gamemode": "adventure",
        "allow-flight": "true",
    }
    (work / "server.properties").write_text(
        "\n".join(f"{k}={v}" for k, v in props.items()) + "\n", encoding="utf-8"
    )
    (work / "eula.txt").write_text("eula=true\n", encoding="utf-8")
    process = subprocess.Popen(
        ["java", "-Xms512M", "-Xmx1600M", "-jar", str(jar.resolve()), "nogui"],
        cwd=work,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
    )
    assert process.stdin is not None and process.stdout is not None
    stdin, stdout = process.stdin, process.stdout
    lines: queue.Queue[str] = queue.Queue()
    history: list[str] = []

    def read() -> None:
        for line in stdout:
            history.append(line)
            lines.put(line)
            print(line, end="", flush=True)

    threading.Thread(target=read, daemon=True).start()

    def send(command: str) -> None:
        stdin.write(command + "\n")
        stdin.flush()

    try:
        await_line(lines, "Done (", timeout=180)
        send("datapack list enabled")
        await_line(lines, "file/craftgym")
        send("execute in minecraft:overworld run forceload add -64 -16 64 223")
        await_line(lines, "Marked")
        conditions = " ".join(
            f"if loaded {x * 16} 100 {z * 16}" for x in range(-4, 5) for z in range(-1, 14)
        )
        deadline = time.monotonic() + 90
        while time.monotonic() < deadline:
            send(f"execute in minecraft:overworld {conditions} run say CRAFTGYM_CHUNKS_READY")
            try:
                await_line(lines, "CRAFTGYM_CHUNKS_READY", timeout=3)
                break
            except TimeoutError:
                continue
        else:
            raise TimeoutError("Arena chunks failed to load")
        send("execute in minecraft:overworld run function craftgym:build/install")
        await_line(lines, "CRAFTGYM_BUILD_DONE")
        # Check each arena's original terrain with actual Minecraft block predicates.
        send("execute in minecraft:overworld run forceload add -64 -16 64 223")
        await_line(lines, "Marked")
        time.sleep(3)
        checks = ["if block 0 100 0 minecraft:sea_lantern"]
        for c in COURSES:
            checks.append(f"if block {c.x} 74 {c.z} minecraft:gray_concrete")
            if c.family == "MLG":
                checks.append(f"if block {c.x} 100 {c.z} minecraft:smooth_quartz")
            elif c.family == "CLUTCH":
                checks.append(f"if block {c.x - 1} 100 {c.z} minecraft:deepslate_tiles")
            elif c.family == "PARKOUR":
                checks.append(f"if block {c.x} 100 {c.z - 12} minecraft:lime_concrete")
            else:
                checks.append(f"if block {c.x} 100 {c.z - 10} minecraft:purple_concrete")
        send("execute in minecraft:overworld " + " ".join(checks) + " run say CRAFTGYM_GEOMETRY_OK")
        await_line(lines, "CRAFTGYM_GEOMETRY_OK", timeout=30)
        send("execute in minecraft:overworld run forceload remove all")
        send("save-all flush")
        send("stop")
        exit_code = process.wait(timeout=90)
        if exit_code:
            raise RuntimeError(f"Server exited {exit_code}")
    finally:
        if process.poll() is None:
            send("stop")
            try:
                process.wait(timeout=30)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()
        (work / "build.log").write_text("".join(history), encoding="utf-8")
    errors = [
        line
        for line in history
        if "Failed to load function" in line
        or ("ERROR" in line and "Yggdrasil Key Fetcher/ERROR" not in line)
    ]
    if errors:
        raise RuntimeError("Server errors:\n" + "".join(errors))
    if not (world / "level.dat").is_file():
        raise RuntimeError("Missing level.dat")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(destination, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        for path in sorted(world.rglob("*")):
            if path.is_file() and path.name not in ("session.lock", "level.dat_old"):
                archive.write(path, "CraftGym/" + str(path.relative_to(world)))
    with zipfile.ZipFile(destination) as archive:
        if archive.testzip() or "CraftGym/level.dat" not in archive.namelist():
            raise RuntimeError("Invalid output archive")
    # Never package server config, logs, JARs, or the EULA marker.
    print(f"World: {destination} ({destination.stat().st_size:,} bytes)")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--server-jar", type=Path, required=True)
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument(
        "--accept-eula",
        action="store_true",
        help="Confirm you accept the official Minecraft server EULA to build locally.",
    )
    parser.add_argument("--version", choices=TARGETS, default=DEFAULT.version)
    args = parser.parse_args()
    if not args.accept_eula:
        parser.error("Read https://www.minecraft.net/eula and explicitly pass --accept-eula.")
    if not shutil.which("java"):
        parser.error("Java 21 is required")
    generate(args.server_jar, args.work, args.output, TARGETS[args.version])


if __name__ == "__main__":
    main()
