"""Build No Invincibility Frames (Rust cdylib + NeoForge Java bridge) on this machine.

Paths can be overridden with environment variables:
  RUST_CARGO       cargo executable                (default E:\\rust\\cargo\\bin\\cargo.exe)
  JDK_HOME         JDK 21 home                     (default E:\\mc\\_jdk\\jdk-21.0.13.1+2)
  MC_LIBRARIES     .minecraft/libraries directory   (default E:\\mc\\.minecraft\\libraries)
  MC_NAMED_JAR     named (Mojmap) 1.21.1 vanilla jar (default E:\\mc\\_mc_named.jar)
  RUST_TARGET_DIR  ASCII-only cargo target dir      (default E:\\mc\\noinvincibilityframes_target)

The cargo target directory must not contain non-ASCII characters because the
MinGW linker cannot open output paths containing Chinese characters.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILD = Path(os.environ.get("NOINVINCIBILITYFRAMES_BUILD", r"E:\mc\noinvincibilityframes_build"))
CARGO = Path(os.environ.get("RUST_CARGO", r"E:\rust\cargo\bin\cargo.exe"))
RUST_TARGET = Path(os.environ.get("RUST_TARGET_DIR", r"E:\mc\noinvincibilityframes_target"))
JDK_HOME = Path(os.environ.get("JDK_HOME", r"E:\mc\_jdk\jdk-21.0.13.1+2"))
MC_LIBRARIES = Path(os.environ.get("MC_LIBRARIES", r"E:\mc\.minecraft\libraries"))
MC_NAMED_JAR = Path(os.environ.get("MC_NAMED_JAR", r"E:\mc\_mc_named.jar"))

MOD_ID = "noinvincibilityframes"
VERSION = "1.1.0"
ARTIFACT = ROOT / "release" / f"noinvincibilityframes-neoforge-1.21.1-{VERSION}.jar"
NATIVE_IN_JAR = "native/windows-x86_64/no_invincibility_frames_core.dll"


def run(cmd, *, cwd=None, env=None, check=True):
    print(">>", " ".join(str(x) for x in cmd))
    result = subprocess.run(cmd, cwd=cwd, env=env)
    if check and result.returncode != 0:
        raise SystemExit(f"command failed with exit code {result.returncode}")
    return result


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def build_rust() -> Path:
    env = os.environ.copy()
    env["RUSTUP_HOME"] = env.get("RUSTUP_HOME", r"E:\rust\rustup")
    env["CARGO_HOME"] = env.get("CARGO_HOME", r"E:\rust\cargo")
    env["PATH"] = str(CARGO.parent) + os.pathsep + env.get("PATH", "")
    env["CARGO_TARGET_DIR"] = str(RUST_TARGET)
    run([str(CARGO), "build", "--release"], cwd=ROOT / "rust-core", env=env)
    run([str(CARGO), "test"], cwd=ROOT / "rust-core", env=env)
    dll = RUST_TARGET / "release" / "no_invincibility_frames_core.dll"
    if not dll.exists():
        raise SystemExit(f"Rust DLL not found: {dll}")
    return dll


def build_java() -> Path:
    # javac on Windows does not reliably support non-ASCII paths in @argfiles,
    # so compile from an ASCII-only mirror of the Java source tree.
    src_mirror = BUILD / "java-src"
    classes = BUILD / "java-classes"
    if src_mirror.exists():
        shutil.rmtree(src_mirror)
    if classes.exists():
        shutil.rmtree(classes)
    shutil.copytree(ROOT / "java" / "src" / "main" / "java", src_mirror)
    classes.mkdir(parents=True, exist_ok=True)

    jars = [str(p) for p in sorted(MC_LIBRARIES.rglob("*.jar"))]
    jars.append(str(MC_NAMED_JAR))
    seen = set()
    cp_entries = []
    for j in jars:
        if j not in seen:
            seen.add(j)
            cp_entries.append(j)
    cp = ";".join(cp_entries)

    sources = [str(p) for p in src_mirror.rglob("*.java")]
    argfile = BUILD / "javac-args.txt"
    lines = ["-encoding", "UTF-8", "-proc:none", "-source", "21", "-target", "21",
             "-cp", cp, "-d", str(classes)] + sources
    argfile.write_text("\n".join(lines) + "\n", encoding="ascii")

    javac = JDK_HOME / "bin" / "javac.exe"
    run([str(javac), f"@{argfile}"])
    return classes


def package(dll: Path, classes: Path) -> Path:
    ARTIFACT.parent.mkdir(parents=True, exist_ok=True)
    resources = ROOT / "java" / "src" / "main" / "resources"
    with zipfile.ZipFile(ARTIFACT, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for p in sorted(classes.rglob("*")):
            if p.is_file():
                z.write(p, p.relative_to(classes).as_posix())
        for p in sorted(resources.rglob("*")):
            if p.is_file():
                z.write(p, p.relative_to(resources).as_posix())
        z.write(dll, NATIVE_IN_JAR)

    with zipfile.ZipFile(ARTIFACT) as z:
        bad = z.testzip()
        if bad:
            raise SystemExit(f"corrupt jar entry: {bad}")
        names = z.namelist()
        if not {"META-INF/neoforge.mods.toml", NATIVE_IN_JAR}.issubset(names):
            raise SystemExit("jar is missing required entries")
        for lang in ("en_us.json", "zh_cn.json"):
            json.loads(z.read(f"assets/{MOD_ID}/lang/{lang}").decode("utf-8"))
        print(f"jar: {ARTIFACT}")
        print(f"entries: {len(names)}")
        print(f"size: {ARTIFACT.stat().st_size} bytes")
        print(f"sha256: {sha256(ARTIFACT)}")
    return ARTIFACT


def main() -> None:
    BUILD.mkdir(parents=True, exist_ok=True)
    dll = build_rust()
    classes = build_java()
    jar = package(dll, classes)
    print(jar)


if __name__ == "__main__":
    main()
