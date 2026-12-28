import argparse
import json
import os
import statistics
import subprocess
import signal
import sys
import time
import traceback

from .cluster import Cluster, CouldNotTest, LowMemory, MemoryGuard
from .compare import FAIL, PASS, UNTESTED, WORDS
from .report import markdown
from .run import Run, load


def one(args, name, **kw):
    """One app on a cluster of its own machines, all removed afterwards whatever happens."""
    guard = cluster = None
    try:
        app = load(name)
        if args.release_cache:
            subprocess.run(["sudo", "-n", "sh", "-c", "sync; echo 1 > /proc/sys/vm/drop_caches"], check=False)
            time.sleep(4)
        guard = MemoryGuard(args.min_free)
        cluster = Cluster(guard)
        out = Run(cluster, app).all(verbose=args.verbose, **kw)
        try:
            guard.check()
        except LowMemory as e:  # also when it came after the last vx call, or was taken for something else
            out.update(code=UNTESTED, error=str(e), low_memory=True)
            print(f"  {WORDS[UNTESTED]}: {e}")
        out["lowest_free_gb"] = round(guard.lowest, 3)
        print(f"  lowest free host memory in this run: {guard.lowest:.3f} GB")
        return out
    except Exception as e:  # a bug of ours is "could not test" too, never a verdict
        if not isinstance(e, CouldNotTest):
            traceback.print_exc()
        print(f"{name}: {WORDS[UNTESTED]}: {e}")
        return {"app": name, "what": "", "code": UNTESTED, "error": str(e), "seconds": 0, "low_memory": isinstance(e, LowMemory)}
    finally:
        if cluster:
            cluster.cleanup()
        if guard:
            guard.close()


def several(args, runs):
    """One run after another. Nothing is started after a run that was stopped for low memory."""
    done = []
    for name, kw in runs:
        done.append(one(args, name, **kw))
        if done[-1].get("low_memory"):
            print(f"stopped for low memory; {len(runs) - len(done)} run(s) not started")
            break
    return done


def save(kind, results):
    folder = os.path.join("runs", time.strftime("%Y%m%d-%H%M%S-") + kind)
    os.makedirs(folder)
    with open(os.path.join(folder, "report.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, indent=1)
    with open(os.path.join(folder, "report.md"), "w", encoding="utf-8") as f:
        f.write(markdown(kind, results))
    print(f"\nreport: {folder}/report.md")


def demo(args):
    quick = {"bisect": False}
    r = several(args, [("python-secrets", quick), ("python-random", quick), ("redis", {})] + ([] if args.quick else [("node-uuid", quick)]))
    save("demo", r)
    want = {"python-secrets": PASS, "python-random": FAIL, "redis": FAIL, "node-uuid": FAIL}
    if any(x["code"] == UNTESTED for x in r):
        return UNTESTED
    fixed = r[2].get("fix", {}).get("code")
    ok = all(x["code"] == want[x["app"]] for x in r) and r[2].get("bisect", {}).get("found") and fixed == PASS
    print("demo: " + ("every step went as expected" if ok else "a step did not go as expected, see the report"))
    return PASS if ok else FAIL


def check(args):
    r = one(args, args.app, bisect=args.bisect or args.fix, fix=args.fix)
    save("check-" + r["app"], [r])
    print(WORDS[r["code"]])
    return r["code"]


def start(args):
    """Only that the app starts in its memory and gives values. Nothing is captured, cloned or compared."""
    guard = cluster = None
    try:
        app = load(args.app)
        guard = MemoryGuard(args.min_free)
        cluster = Cluster(guard)
        m = cluster.boot(app)
        got = Run(cluster, app).emit(m, 3)
        print("values:", *got)
        for h in app.get("health", []):
            print(f"{h['name']}:", cluster.sh(m, h.get("run") or h["same_as_source"]).strip())
        print(cluster.sh(m, "grep -E 'MemTotal|MemAvailable' /proc/meminfo").strip())
        return PASS if len(got) == 3 else UNTESTED
    finally:
        if cluster:
            cluster.cleanup()
        if guard:
            guard.close()


def repeat(args):
    r = several(args, [(args.app, {})] * args.runs)
    save("repeat-" + r[0]["app"], r)
    b = [x["bisect"] for x in r if "bisect" in x]
    found = [x for x in b if x["found"]]
    print(f"found and confirmed in {len(found)} of {args.runs} runs")
    for x in found:
        print("  " + "; ".join(f"{g['where']} + {g['offset']}, {g['blocks']} blocks" for g in x["groups"]) + f", {x['forks']} forks, {x['seconds']:.1f} s")
    if found:
        print(f"median bisect time {statistics.median(x['seconds'] for x in found):.1f} s")
    return PASS if len(found) == args.runs else UNTESTED if len(b) < args.runs else FAIL


def main():
    p = argparse.ArgumentParser(prog="twin-check", description="Finds values that repeat across clones of a virtax point, "
                                "and the memory behind them. Exit codes: 0 pass, 1 fail, 2 could not test.")
    p.add_argument("--min-free", type=float, default=1.05, help="stop when the host has less free memory than this, in GB")
    p.add_argument("--verbose", action="store_true", help="show every trial of the bisect")
    p.add_argument("--release-cache", action="store_true", help="drop the file cache before each app, with sudo (for WSL)")
    s = p.add_subparsers(dest="what", required=True)
    d = s.add_parser("demo", help="everything: a known pass, a known fail, and Redis found, fixed and checked again")
    d.add_argument("--quick", action="store_true", help="leave out Node")
    c = s.add_parser("check", help="check one app: a name from apps/, or a .json file")
    c.add_argument("app")
    c.add_argument("--bisect", action="store_true")
    c.add_argument("--fix", action="store_true", help="bisect, then try the demonstration fix")
    r = s.add_parser("repeat", help="the whole check several times, each from a fresh boot and capture")
    r.add_argument("app")
    r.add_argument("--runs", type=int, default=5)
    b = s.add_parser("start", help="only see that an app starts and gives values; nothing is compared")
    b.add_argument("app")
    s.add_parser("clean", help="remove the machines and points of runs that were killed")
    args = p.parse_args()
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(UNTESTED))
    try:
        return {"demo": demo, "check": check, "repeat": repeat, "start": start, "clean": clean}[args.what](args)
    except Exception:
        traceback.print_exc()
        print(WORDS[UNTESTED])
        return UNTESTED


def clean(args):
    print("removed %d machines and %d points" % Cluster().clean_all())
    return PASS
