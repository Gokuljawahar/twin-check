#!/bin/sh
# The C++ repair from start to finish: compile the tiny server, compare clones, find the memory, repair it, compare again.
# Needs g++ and what twin-check needs. Exits with 0 only if every step worked.
cd "$(dirname "$0")" || exit 2
echo "Compiling a tiny C++ server that makes its values with std::mt19937_64"
python3 apps/build.py cpp-mt || exit 2
./twin-check "$@" check cpp-mt --fix  # exits with 1 when the clones repeat values, which is expected here
exec python3 - <<'P'
import glob, json, sys
sys.path.insert(0, "tests")
from gate import judge
r = json.load(open(sorted(glob.glob("runs/*check-cpp-mt/report.json"))[-1], encoding="utf-8"))[0]
for title, part in (("BEFORE the repair", r.get("before")), ("AFTER the repair", r.get("fix"))):
    if part and part.get("clones"):
        a, b = part["clones"]
        print(f"\n{title}: {len(set(a) & set(b))} of {len(a)} values shared\n  {'clone 1':34}clone 2")
        for x, y in list(zip(a, b))[:4]:
            print(f"  {x:34}{y}")
for name, ok in r.get("fix", {}).get("health", {}).items():
    print(f"  {name}: {'yes' if ok else 'NO'}")
got = judge(r)
print(f"\nC++ repair: {got}")
sys.exit({"success": 0, "fail": 1}.get(got, 2))
P
