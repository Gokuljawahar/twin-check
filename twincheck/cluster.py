"""Everything Twin Check asks of virtax, through the vx command."""
import base64
import hashlib
import json
import os
import shutil
import subprocess
import threading
import time
from concurrent.futures import ThreadPoolExecutor

POWERSHELL = "/mnt/c/Windows/System32/WindowsPowerShell/v1.0/powershell.exe"


class CouldNotTest(Exception):
    """The test could not be carried out. This is never a pass and never a fail."""


class LowMemory(CouldNotTest):
    """The host ran short of memory. Nothing else may start after this."""


class MemoryGuard:
    """Raises LowMemory from the next vx call once the host is short of memory."""

    blind = False

    def __init__(self, min_free_gb):
        self.min, self.low, self.lowest, self.stop = min_free_gb, None, 1e9, threading.Event()
        self.proc = None
        if os.path.exists(POWERSHELL):  # WSL: the memory that runs out first is Windows'
            loop = ("while($true){(Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory;"
                    "[Console]::Out.Flush();Start-Sleep -Milliseconds 1500}")
            self.proc = subprocess.Popen([POWERSHELL, "-NoProfile", "-c", loop], text=True,
                                         stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                         stderr=subprocess.DEVNULL)
            first = self.proc.stdout.readline().strip()
            self.see(int(first) / 1048576 if first.isdigit() else 0)
        else:
            self.see(self.linux_free())
        threading.Thread(target=self.watch, daemon=True).start()

    @staticmethod
    def linux_free():
        with open("/proc/meminfo") as f:
            return next(int(l.split()[1]) for l in f if l.startswith("MemAvailable")) / 1048576

    def see(self, gb):
        self.lowest = min(self.lowest, gb)
        if gb < self.min and self.low is None:
            self.low = gb

    def watch(self):
        if self.proc:
            for line in self.proc.stdout:
                if line.strip().isdigit():
                    self.see(int(line) / 1048576)
            self.blind = True  # the watcher has ended, so nobody is looking any more
        else:
            while not self.stop.wait(1.5):
                self.see(self.linux_free())

    def check(self):
        if self.low is not None:
            raise LowMemory(f"only {self.low:.3f} GB of host memory free, under the limit of {self.min} GB")
        if self.blind:
            raise LowMemory("the watch on host memory ended, so it is not known how much is free")

    def close(self):
        self.stop.set()
        if self.proc:
            self.proc.kill()


class Cluster:
    def __init__(self, guard=None):
        self.vx_path = os.environ.get("VX") or shutil.which("vx")
        if not self.vx_path:
            raise CouldNotTest("vx is not on PATH; set VX to its path")
        self.guard, self.machines, self.points, self.disks, self.n = guard, [], [], [], 0
        self.net, self.later = None, ThreadPoolExecutor(2)
        self.leaving, self.lock = [], threading.Lock()

    def vx(self, *args, ok=True, timeout=120, stdin=None, guarded=True):
        if guarded and self.guard:
            self.guard.check()
        try:
            r = subprocess.run([self.vx_path, *args], capture_output=True, text=True, timeout=timeout,
                               **({"input": stdin} if stdin is not None else {"stdin": subprocess.DEVNULL}))
        except subprocess.TimeoutExpired:
            if ok:
                raise CouldNotTest(f"vx {' '.join(args[:2])} did not finish in {timeout} s")
            return None
        if r.returncode and ok:
            raise CouldNotTest(f"vx {' '.join(args[:2])}: {(r.stderr or r.stdout).strip()[-400:]}")
        return r.stdout if r.returncode == 0 else None

    def json(self, *args, **kw):
        return json.loads(self.vx(*args, "--json", **kw))

    def sh(self, machine, script, ok=True, timeout=60, stdin=None):
        extra = ["--input"] if stdin is not None else []
        return self.vx("machine", "exec", machine, "--no-terminal", "--user", "0", *extra, "--", "sh", "-c", script,
                       ok=ok, timeout=timeout, stdin=stdin)

    def name(self, what):
        self.n += 1
        return f"twin-check-{what}-{self.n}"

    def items(self, kind):
        got = self.json(kind, "list")
        return got if isinstance(got, list) else next((v for v in got.values() if isinstance(v, list)), [])

    def image(self, image):
        """The disk of an image, kept between runs so it is downloaded once."""
        name = "twin-check-image " + image
        for d in self.items("disk"):
            if d.get("name") == name:
                return d["id"]
        disk = self.json("disk", "from-image", image, "--name", name)["id"]
        self.vx("disk", "wait", disk, timeout=300)
        return disk

    def built(self, app):
        """The disk to boot the app from. An app of ours has files to add (apps/build.py makes them); the disk with them
        is made once and kept like an image."""
        base = self.image(app["image"])
        if "files" not in app:
            return base
        here = os.path.join(os.path.dirname(os.path.dirname(os.path.realpath(__file__))), "apps")
        try:
            files = {to: open(os.path.join(here, path), "rb").read() for to, path in app["files"].items()}
        except OSError as e:
            raise CouldNotTest(f"{e}; build it first: python3 apps/build.py {app['name']}")
        mark = hashlib.sha256(app["image"].encode() + b"".join(to.encode() + data for to, data in files.items())).hexdigest()[:12]
        name = f"twin-check-image {app['name']} {mark}"
        for d in self.items("disk"):
            if d.get("name") == name:
                return d["id"]
        disk = self.json("disk", "copy", base, "--name", self.name("build"))["id"]
        self.disks.append(disk)
        self.vx("disk", "wait", disk)
        m = self.json("machine", "create", disk, "--name", self.name("build"), "--memory", "256M", "--net", "eth0=" + self.network(),
                      "--command", "sh", "--command", "-c", "--command", "sleep 3600 & wait", "--wait")["id"]
        self.machines.append(m)
        for to, data in files.items():
            self.sh(m, f"mkdir -p $(dirname {to}) && base64 -d >{to} && chmod 755 {to}", stdin=base64.b64encode(data).decode())
            got = self.sh(m, f"sha256sum {to}; sync").split()[0]
            if got != hashlib.sha256(data).hexdigest():
                raise CouldNotTest(f"{to} did not arrive whole in the machine")
        done = self.json("disk", "copy", disk, "--name", self.name("built"))["id"]
        self.disks.append(done)
        self.vx("disk", "wait", done)
        self.vx("disk", "update", done, "--name", name)
        self.disks.remove(done)
        self.remove(m)
        return done

    def network(self):
        if not self.net:
            name = "twin-check"
            self.net = next((n["id"] for n in self.items("network") if n.get("name") == name), None) \
                or self.json("network", "create", "--name", name)["id"]
        return self.net

    def boot(self, app):
        """A fresh boot. A one-line shell is the parent: Linux ignores SIGSTOP sent to process 1."""
        name = self.name("boot")
        disk = self.json("disk", "copy", self.built(app), "--name", name)["id"]
        self.disks.append(disk)
        self.vx("disk", "wait", disk)
        m = self.json("machine", "create", disk, "--name", name, "--memory", app.get("memory", "256M"),
                      "--net", "eth0=" + self.network(), "--command", "sh", "--command", "-c",
                      "--command", "trap 'exit 0' TERM; " + app["command"] + " & wait", "--wait")["id"]
        self.machines.append(m)
        self.wait_ready(m, app)
        if app.get("setup"):
            self.sh(m, app["setup"])
        return m

    def wait_ready(self, m, app, seconds=25):
        end = time.time() + seconds
        while time.time() < end:
            if self.sh(m, app["ready"], ok=False, timeout=5) is not None:
                return
            time.sleep(0.2)
        raise CouldNotTest(f"{app['name']} was not ready after {seconds} s")

    def capture(self, machine):
        p = self.json("machine", "capture", machine, "--name", self.name("point"))["id"]
        self.points.append(p)
        self.vx("point", "wait", p)
        boot = next(d["disk"] for d in self.json("point", "get", p)["disks"] if d["name"] == "boot")
        return p, boot

    def fork(self, point):
        name = self.name("fork")
        disk = self.json("disk", "copy", point[1], "--name", name)["id"]
        self.disks.append(disk)
        m = self.json("machine", "create", disk, "--point", point[0], "--name", name,
                      "--net", "eth0=" + self.network(), "--wait")["id"]
        self.machines.append(m)
        return m

    def remove(self, m):
        """`machine stop` returns before the machine has stopped, so ask until it is gone."""
        self.vx("machine", "stop", m, ok=False, guarded=False)
        for _ in range(80):
            if self.vx("machine", "remove", m, "--disks", "all", ok=False, guarded=False) is not None:
                if m in self.machines:
                    self.machines.remove(m)
                return
            time.sleep(0.2)

    def remove_soon(self, m):
        """Removes it in the background, never with more than two machines waiting to go."""
        with self.lock:
            self.leaving = [f for f in self.leaving if not f.done()]
            wait = [self.leaving.pop(0) for _ in range(len(self.leaving) - 1)]
            self.leaving.append(self.later.submit(self.remove, m))
        for f in wait:
            f.result()

    def clean_all(self):
        """Machines and points of runs that were killed. Images and the network stay."""
        self.machines = [m["id"] for m in self.items("machine") if m["name"].startswith("twin-check-")]
        self.points = [p["id"] for p in self.items("point") if p["name"].startswith("twin-check-")]
        self.disks = [d["id"] for d in self.items("disk") if d.get("name", "").startswith("twin-check-")
                      and not d["name"].startswith("twin-check-image ")]
        n = len(self.machines), len(self.points)
        self.cleanup()
        return n

    def cleanup(self):
        self.later.shutdown(wait=True)
        for m in list(self.machines):
            self.remove(m)
        for p in self.points:
            self.vx("point", "remove", p, ok=False, guarded=False)
        for d in self.disks:  # most are gone with their machines
            self.vx("disk", "remove", d, ok=False, guarded=False)
        self.points, self.disks = [], []
