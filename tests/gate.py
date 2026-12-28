"""The gate test: the four servers, one after another. Rules in NOTES.md. python3 tests/gate.py [app ...]

Ends at the first low-memory result, or at the second clear fail. Each result is in runs/ as soon as it is known."""
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))


def judge(r):
    """'success', 'fail' or 'could not test' for one report."""
    if r.get("low_memory") or r["code"] == 2 or r.get("error"):
        return "could not test"
    fix = r.get("fix", {})
    if r["code"] == 1 and r.get("bisect", {}).get("found") and fix.get("code") == 0 and all(fix["health"].values()):
        return "success"
    return "fail"  # also when no value repeated: then there was nothing to repair, and it shows nothing


def main(apps, options=()):
    fails = 0
    for app in apps:
        before = set(os.listdir("runs")) if os.path.isdir("runs") else set()
        subprocess.run([os.path.join(ROOT, "twin-check"), *options, "check", app, "--fix"], stdin=subprocess.DEVNULL)
        new = [d for d in os.listdir("runs") if d not in before and d.endswith("check-" + app)] if os.path.isdir("runs") else []
        if len(new) != 1:
            print(f"GATE {app}: could not test, no report was saved; stopped", flush=True)
            return 2
        with open(os.path.join("runs", new[0], "report.json"), encoding="utf-8") as f:
            r = json.load(f)[0]
        got = judge(r)
        print(f"GATE {app}: {got} (runs/{new[0]})", flush=True)
        if r.get("low_memory"):
            print("GATE stopped: low memory", flush=True)
            return 2
        fails += got == "fail"
        if fails == 2:
            print("GATE stopped: two clear fails, 3 of 4 is no longer possible", flush=True)
            return 1
    return 0


if __name__ == "__main__":
    opts = [a for a in sys.argv[1:] if a.startswith("--")]
    sys.exit(main([a for a in sys.argv[1:] if not a.startswith("--")] or ["cpp-mt", "ruby-random", "go-rand", "rust-small"], opts))
