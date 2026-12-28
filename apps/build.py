"""Compiles one of our tiny servers into apps/bin, outside virtax: python3 apps/build.py cpp-mt|go-rand|rust-small

One compile job. Stops the compiler, and exits with 2, when the host runs short of memory. Set GO, CARGO or CXX to use a
compiler that is not on PATH."""
import hashlib
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.realpath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from twincheck.cluster import LowMemory, MemoryGuard  # noqa: E402

CARGO = """[package]
name = "server"
version = "0.1.0"
edition = "2021"
[dependencies]
rand = { version = "=0.8.5", features = ["small_rng"] }
"""
CXX, GO, RUST = os.environ.get("CXX", "g++"), os.environ.get("GO", "go"), os.environ.get("CARGO", "cargo")
MUSL = "x86_64-unknown-linux-musl"
APPS = {  # source, its name in the build folder, the command, what it makes
    "cpp-mt": ("server.cpp", "server.cpp", [CXX, "-O2", "-std=c++17", "-static", "-s", "-o", "server", "server.cpp"], "server"),
    "go-rand": ("server.go", "main.go", [GO, "build", "-p", "1", "-trimpath", "-ldflags=-s -w", "-o", "server", "main.go"], "server"),
    "rust-small": ("server.rs", "src/main.rs", [RUST, "build", "--release", "-j", "1", "--target", MUSL], f"target/{MUSL}/release/server"),
}


def guarded(command, guard, **kw):
    """Runs a command and everything it starts, and ends all of it at the first low-memory reading."""
    guard.check()
    p = subprocess.Popen(command, start_new_session=True, stdin=subprocess.DEVNULL, **kw)
    try:
        while p.poll() is None:
            guard.check()
            time.sleep(0.2)
    finally:
        if p.poll() is None:
            os.killpg(p.pid, signal.SIGKILL)
            p.wait()
    return p.returncode


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in APPS:
        sys.exit(__doc__)
    name = sys.argv[1]
    source, to, command, made = APPS[name]
    guard = MemoryGuard(float(os.environ.get("MIN_FREE", "1.05")))
    try:
        with tempfile.TemporaryDirectory() as work:
            os.makedirs(os.path.join(work, "src"))
            shutil.copy(os.path.join(HERE, "src", source), os.path.join(work, to))
            if name == "rust-small":
                with open(os.path.join(work, "Cargo.toml"), "w") as f:
                    f.write(CARGO)
            env = dict(os.environ, CGO_ENABLED="0", GOMAXPROCS="1", GOTOOLCHAIN="local")
            if guarded(command, guard, cwd=work, env=env):
                print(f"{name}: the compiler failed")
                return 1
            os.makedirs(os.path.join(HERE, "bin"), exist_ok=True)
            out = os.path.join(HERE, "bin", name)
            shutil.copy(os.path.join(work, made), out)
        with open(out, "rb") as f:
            print(f"{name}: {os.path.getsize(out)} bytes, sha256 {hashlib.sha256(f.read()).hexdigest()}")
        return 0
    except LowMemory as e:
        print(f"{name}: stopped: {e}")
        return 2
    finally:
        print(f"lowest free host memory: {guard.lowest:.3f} GB")
        guard.close()


if __name__ == "__main__":
    sys.exit(main())
