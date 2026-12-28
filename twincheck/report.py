from .compare import UNTESTED, WORDS


def markdown(kind, results):
    o = [f"# Twin Check report: {kind}", ""]
    for r in results:
        o += [f"## {r['app']}", "", r.get("what", ""), "", f"**{WORDS[r['code']]}**", ""]
        if r.get("error"):
            o += [r["error"], ""]
        if "before" in r:
            b = r["before"]
            o += [b["why"] + ".", "", "First value from each machine:", "", "| Machine | First value |", "|---|---|"]
            o += [f"| Clone {i} | `{l[0]}` |" for i, l in enumerate(b["clones"], 1) if l]
            o += [f"| Fresh boot {i} | `{l[0]}` |" for i, l in enumerate(b["fresh"], 1) if l] + [""]
        if r.get("also_same"):
            o += ["Also the same in both clones, made before the capture: " + ", ".join(f"`{x}`" for x in r["also_same"]), ""]
        if "bisect" in r:
            b = r["bisect"]
            o += ["### Where it comes from", "", f"Read {b['memory_read'] / 1e6:.1f} MB of the app's writable memory "
                  f"({b['memory_skipped'] / 1e6:.0f} MB skipped as too large), {b['candidates']} candidate blocks, "
                  f"{b['forks']} throwaway forks, {b['seconds']:.1f} s.", ""]
            for g in b.get("groups", []):
                kinds = ", ".join(f"{g['kinds'].count(k)} {k}" for k in dict.fromkeys(g["kinds"]))
                o += [f"- Process `{g['process']}` (pid {g['pid']}), `{g['where']}` + `{g['offset']}`: "
                      f"{g['blocks']} blocks within {g['bytes']} bytes ({kinds}), part of a run of {g['run_bytes']} bytes"]
            o += ["", "Changing only these blocks changes the values." if b["found"] else f"Not found: {b['why']}.",
                  f"Of {b['candidates']} candidates, {b['checked']} were settled by experiment, {b['left_out']} stop the app when changed"
                  f" and so say nothing, and {b['unchecked']} were not reached."]
            if b["found"]:
                o += ["Outside the group, no settled block changes the values."]
            o += [""]
        if "fix" in r:
            f = r["fix"]
            o += ["### After the demonstration fix", "", f"**{WORDS[f['code']]}**", "", f["why"] + ".", ""]
            if f["code"] != UNTESTED:
                o += [f"- Values given before the fresh bytes were written: {f['values_before_the_write']}"]
                o += [f"- {k}: {'yes' if v else 'no'}" for k, v in f["health"].items()]
                if f["still_same"]:
                    o += ["- Still the same in both clones: " + ", ".join(f"`{x}`" for x in f["still_same"])]
                o += [f"- First value, clone {i}: `{l[0]}`" for i, l in enumerate(f["clones"], 1) if l]
            o += ["", "This is a demonstration, not a production patch.", ""]
        o += [f"Took {r['seconds']:.0f} s.", ""]
    return "\n".join(o)
