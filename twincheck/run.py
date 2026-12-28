"""The whole check for one app: capture, compare, bisect, fix, compare again."""
import json
import os
import threading
import time
from concurrent.futures import ThreadPoolExecutor

from . import scan
from .bisect import NotFound, Search
from .cluster import CouldNotTest
from .compare import FAIL, PASS, UNTESTED, WORDS, judge

APPS = os.path.join(os.path.dirname(os.path.dirname(os.path.realpath(__file__))), "apps")
VALUES = 20
TRIAL_VALUES = 5


def load(name):
    path = name if name.endswith(".json") else os.path.join(APPS, name + ".json")
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError) as e:
        raise CouldNotTest(f"no usable app description at {path}: {e}")


class Run:
    def __init__(self, cluster, app, say=print):
        self.c, self.app, self.say, self.t0, self.lock = cluster, app, say, time.time(), threading.Lock()
        self.out = {"app": app["name"], "what": app["what"], "image": app["image"], "timings": {}}

    def step(self, text):
        self.say(f"  [{time.time() - self.t0:5.1f}s] {text}")

    def emit(self, m, n=VALUES, ok=True, timeout=30):
        got = self.c.sh(m, self.app["emit"].replace("{n}", str(n)), ok=ok, timeout=timeout)
        return (got or "").split()

    def watch(self, m):
        return self.c.sh(m, self.app["watch"]).split() if self.app.get("watch") else []

    def ask(self, machines):
        """One machine at a time, and at different times, so equal clocks don't look like repeats."""
        lists = []
        for m in machines:
            lists.append(self.emit(m))
            time.sleep(1.1)
        return lists

    def forks(self, point, n=2):
        with ThreadPoolExecutor(n) as pool:
            return list(pool.map(lambda _: self.c.fork(point), range(n)))

    def boot(self):
        m = self.c.boot(self.app)
        if self.app.get("warm", 1):
            self.emit(m, self.app.get("warm", 1))
        return m

    def compare(self):
        c = self.c
        src = self.boot()
        self.healthy = {h["name"]: c.sh(src, h["same_as_source"]).strip()
                        for h in self.app.get("health", []) if "same_as_source" in h}
        t = time.time()
        running = c.capture(src)
        self.out["timings"]["capture"] = time.time() - t
        self.procs = scan.pause(c, src)
        self.paused = c.capture(src)
        c.remove(src)
        self.step("captured the running app, then captured it again with its processes paused")
        t = time.time()
        clones = self.forks(running)
        self.out["timings"]["two forks at once"] = time.time() - t
        lists, watched = self.ask(clones), [self.watch(m) for m in clones]
        for m in clones:
            c.remove(m)
        self.step("asked 2 clones for values")
        self.fresh, self.fresh_memory = [], None
        for i in range(2):
            m = self.boot()
            self.fresh += self.ask([m])
            if i == 1 and self.want_memory:
                self.fresh_memory = scan.Memory(c, m, scan.pause(c, m))
            c.remove(m)
        self.step("asked 2 fresh boots for values")
        code, why = judge(lists, self.fresh)
        self.out["before"] = {"code": code, "verdict": WORDS[code], "why": why, "clones": lists, "fresh": self.fresh}
        if self.app.get("watch"):
            self.out["also_same"] = [w for w in watched[0] if w in watched[1]]
        return code

    def trial(self, blocks):
        m = self.c.fork(self.paused)
        try:
            if blocks:
                scan.write(self.c, m, self.memory, {b[:2]: scan.flip(self.memory, b) for b in blocks})
            scan.resume(self.c, m)
            t = time.time()
            got = self.emit(m, TRIAL_VALUES, ok=False, timeout=10 if self.usual is None else 1.5 + 5 * self.usual)
            if len(got) != TRIAL_VALUES or any(len(g) != len(r) for g, r in zip(got, self.fresh[0])):
                return "broke"
            if self.reference is None:
                self.reference, self.usual = got, time.time() - t
            return "same" if got == self.reference else "diverged"
        finally:
            self.c.remove_soon(m)

    def traced(self, blocks):
        t, got = time.time(), self.trial(blocks)
        self.out.setdefault("trials", []).append([len(blocks), got, round(time.time() - t, 2)])
        if self.verbose:
            at = f"{blocks[0][1]:x}-{blocks[-1][1]:x}" if blocks else "no change"
            self.step(f"    trial: {len(blocks)} blocks {at}: {got}, {time.time() - t:.2f} s")
        self.progress()
        return got

    def progress(self):
        """Kept on disk after every trial, so a run that is stopped still says how far it got."""
        s = self.search
        so_far = {"app": self.app["name"], "candidates": s.total, "settled": s.checked, "could_not_test": len(s.left_out),
                  "trials": s.trials, "seconds": round(time.time() - self.t0, 1), "groups": [[self.place(b) for b in g] for g in list(s.groups)]}
        self.out["progress"] = so_far
        os.makedirs("runs", exist_ok=True)
        with self.lock, open(os.path.join("runs", f"progress-{self.app['name']}.json"), "w", encoding="utf-8") as f:
            json.dump(so_far, f, indent=1)

    def locate(self):
        t, c = time.time(), self.c
        m = c.fork(self.paused)
        self.memory = scan.Memory(c, m, self.procs)
        scan.resume(c, m)
        self.emit(m, 3)
        after = scan.Memory(c, m, scan.pause(c, m))
        c.remove(m)
        self.runs = scan.candidates(self.memory, self.fresh_memory, after)
        self.step(f"read {self.memory.size / 1e6:.1f} MB of writable memory in {len(self.procs)} process(es): "
                  f"{sum(map(len, self.runs))} candidate blocks in {len(self.runs)} runs")
        self.reference = self.usual = None
        s = self.search = Search(self.traced, self.runs)
        res = {"memory_read": self.memory.size, "memory_skipped": self.memory.skipped, "candidates": s.total,
               "processes": {str(p): v["command"] for p, v in self.procs.items()}}
        try:
            self.groups, res["found"], res["groups"] = s.find(), True, []
            for g in self.groups:
                pid, lo, _ = g[0]
                _, start, _, label, base = self.memory.region(pid, lo)
                run = next(r for r in self.runs if g[0] in r)
                res["groups"].append({"run_bytes": run[-1][1] + 16 - run[0][1], "pid": pid, "process": self.procs[pid]["command"], "where": label,
                                      "offset": hex(lo - base), "blocks": len(g), "bytes": g[-1][1] + 16 - lo,
                                      "kinds": ["random-looking" if b[2] == "random" else "counter-like" for b in g]})
        except NotFound as e:
            self.groups, res["found"], res["why"] = [], False, str(e)
        res.update(forks=s.trials, left_out=len(s.left_out), could_not_test=[self.place(b) for b in s.left_out], checked=s.checked, unchecked=s.total - s.checked - len(s.left_out), seconds=time.time() - t)
        res["result"] = ("failed" if not res["found"] else "worked" if s.checked >= 0.9 * s.total else "partly worked")
        self.out["bisect"] = res
        self.step(f"bisect: {'found' if res['found'] else 'NOT found, ' + res['why']} after {s.trials} throwaway forks, {res['seconds']:.1f} s")
        for g in res.get("groups", []):
            self.step(f"  process '{g['process']}' (pid {g['pid']}), {g['where']} + {g['offset']}: {g['blocks']} blocks in {g['bytes']} bytes, part of a run of {g['run_bytes']}")
        self.step(f"  checked {res['checked']} of {res['candidates']} blocks; {res['left_out']} could not be tested, because changing them stops the app; {res['unchecked']} not reached")
        return res["found"]

    def place(self, block):
        _, _, _, label, base = self.memory.region(*block[:2])
        return f"{label} + {block[1] - base:#x} (pid {block[0]})"

    def refresh(self, m, blocks, gentle):
        scan.write(self.c, m, self.memory, {b[:2]: scan.fresh_bytes(self.memory.read(*b[:2], 16), gentle) for b in blocks})

    def fix(self):
        """A demonstration, not a production patch: new random bytes in the whole run around each found group, before the app runs again."""
        c, checks, lists, seeds = self.c, {}, [], [b for r in self.runs if any(g[0] in r for g in self.groups) for b in r if b[2] == "random"]
        if not seeds:
            self.out["fix"] = {"code": UNTESTED, "why": "the group has no random-looking block to refresh"}
            return UNTESTED
        early, gentle = 0, False
        m = c.fork(self.paused)  # does the app survive entirely fresh bytes? If not, use gentle ones
        self.refresh(m, seeds, gentle)
        scan.resume(c, m)
        if len(self.emit(m, TRIAL_VALUES, ok=False)) != TRIAL_VALUES:
            gentle = True
            self.step("entirely fresh bytes stop the app, so the first and last 4 bits of each word are kept")
        c.remove(m)
        clones = self.forks(self.paused)
        for m in clones:
            if any(p["state"] not in "Tt" for p in scan.processes(c, m).values()):
                raise CouldNotTest("the app was already running when its fork started")
            asked = c.sh(m, "timeout 2 sh -c '" + self.app["emit"].replace("{n}", "1").replace("'", "'\\''") + "'; true") or ""
            early += len(asked.split())
            self.refresh(m, seeds, gentle)
        for m in clones:
            scan.resume(c, m)
        lists = [self.emit(m, ok=False) for m in clones]
        if any(len(l) != VALUES for l in lists):
            self.out["fix"] = {"code": FAIL, "verdict": WORDS[FAIL], "why": "the app stopped giving values after the fix",
                               "clones": lists, "values_before_the_write": early, "health": {}, "still_same": []}
            self.step("the fix failed: the app stopped giving values")
            return FAIL
        for h in self.app.get("health", []):
            want = h.get("expect") or self.healthy[h["name"]]
            checks[h["name"]] = all(c.sh(m, h.get("run") or h["same_as_source"]).strip() == want for m in clones)
        watched = [self.watch(m) for m in clones]
        for m in clones:
            c.remove(m)
        code, why = judge(lists, self.fresh)
        if early:
            code, why = FAIL, f"{early} value(s) came out before the fix was written"
        elif not all(checks.values()):
            code, why = FAIL, "the app does not work normally after the fix"
        self.out["fix"] = {"code": code, "verdict": WORDS[code], "why": why, "clones": lists, "values_before_the_write": early,
                           "gentle": gentle, "health": checks, "still_same": [w for w in (watched[0] if watched else []) if w in watched[1]]}
        self.step(f"after the fix: {WORDS[code]} ({why})")
        for k, v in checks.items():
            self.step(f"  {k}: {'yes' if v else 'NO'}")
        return code

    def all(self, bisect=True, fix=True, verbose=False):
        self.verbose = verbose
        self.want_memory = bisect
        self.say(f"\n{self.app['name']}: {self.app['what']}")
        try:
            code = self.compare()
            self.step(f"{WORDS[code]} ({self.out['before']['why']})")
            if code == FAIL and bisect and self.locate() and fix:
                self.fix()
                self.step(f"values given before the fix was written: {self.out['fix'].get('values_before_the_write')}")
        except CouldNotTest as e:
            code, self.out["error"] = UNTESTED, str(e)
            self.step(f"{WORDS[UNTESTED]}: {e}")
        self.out["code"], self.out["seconds"] = code, time.time() - self.t0
        return self.out
