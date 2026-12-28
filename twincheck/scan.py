"""Reads and changes the memory of the processes in a machine, from inside it, with sh, dd, gzip and base64.

A block is 16 bytes, at any multiple of 8. A block is a candidate for the state behind a repeated value when it is
  - random-looking, and not found anywhere in the memory of a fresh boot of the same app, or
  - counter-like: a small number that went up a little while the app made values.
Nothing here knows about any particular app or random number generator.
"""
import base64
import bisect as bs
import os
import struct
import zlib

from .cluster import CouldNotTest

BLOCK, PAGE = 16, 4096
MOST_PER_REGION = 32 << 20
NEAR = 32  # blocks this close are one run
ZERO = bytes(PAGE)

# The app's processes: everything that descends from process 1, except process 1 (our shell).
# A command run by `vx machine exec` descends from process 0, so it is never among them.
PIDS = r'''
pids() { for d in /proc/[0-9]*; do p=${d#/proc/}; [ "$p" = 1 ] && continue; q=$p
  while [ "$q" != 1 ] && [ "$q" != 0 ] && [ -n "$q" ]; do q=$(sed -n 's/^PPid:[^0-9]*//p' /proc/$q/status 2>/dev/null); done
  [ "$q" = 1 ] && echo $p; done; }
'''


def processes(cluster, m):
    out = cluster.sh(m, PIDS + 'for p in $(pids); do echo "$p $(sed -n "s/^State:[^A-Za-z]*\\(.\\).*/\\1/p" /proc/$p/status)'
                     ' $(tr "\\000\\n" "  " </proc/$p/cmdline | cut -c1-120)"; done')
    procs = [l.split(None, 2) for l in out.splitlines() if l.strip()]
    return {int(p[0]): {"state": p[1], "command": p[2].strip() if len(p) > 2 else "?"} for p in procs if len(p) > 1}


def pause(cluster, m):
    cluster.sh(m, PIDS + "kill -STOP $(pids); sleep 0.2")
    procs = processes(cluster, m)
    if not procs or any(p["state"] not in "Tt" for p in procs.values()):
        raise CouldNotTest(f"not every process stopped when paused: {procs}")
    return procs


def resume(cluster, m):
    cluster.sh(m, PIDS + "kill -CONT $(pids)")


class Memory:
    """A copy of the writable private memory of every process of the app."""

    def __init__(self, cluster, m, procs):
        self.regions, self.skipped, self.procs = [], 0, procs
        for pid in procs:
            maps, wanted, last = cluster.sh(m, f"cat /proc/{pid}/maps").splitlines(), [], (0, "")
            for line in maps:
                w = line.split(None, 5)
                lo, hi = (int(x, 16) for x in w[0].split("-"))
                path = w[5].strip() if len(w) > 5 else ""
                label = path or (last[1] if last[0] == lo and last[1].startswith("/") else "anonymous")
                last = (hi, label)
                base = next((int(l.split("-")[0], 16) for l in maps if l.endswith(label)), lo) if label[0] == "/" else lo
                if not w[1].startswith("rw-p") or path.startswith(("[stack", "[v")):
                    continue
                if hi - lo > MOST_PER_REGION:
                    self.skipped += hi - lo
                    continue
                wanted.append((lo, hi, label, base))
            wanted = self.true_labels(cluster, m, pid, wanted)
            script = "".join(f"dd if=/proc/{pid}/mem bs=4096 skip={lo // PAGE} count={(hi - lo) // PAGE} 2>/dev/null"
                             " | gzip -1 | base64 | tr -d '\\n'; echo\n" for lo, hi, _, _ in wanted)
            lines = cluster.sh(m, script, timeout=90).splitlines() if wanted else []
            for (lo, hi, label, base), line in zip(wanted, lines):
                data = zlib.decompress(base64.b64decode(line), 31) if line else b""
                self.regions.append((pid, lo, data, label, base))
        self.regions.sort(key=lambda r: r[:2])
        self.keys = [r[:2] for r in self.regions]

    @staticmethod
    def true_labels(cluster, m, pid, wanted):
        """Memory right after a program's data is the rest of its data only as far as its ELF header says."""
        bases = sorted({base for lo, _, label, base in wanted if label[0] == "/"})
        script = "".join(f"dd if=/proc/{pid}/mem bs=4096 skip={b // PAGE} count=1 2>/dev/null | base64 | tr -d '\\n'; echo\n" for b in bases)
        ends = {}
        for b, line in zip(bases, cluster.sh(m, script).splitlines() if bases else []):
            page = base64.b64decode(line)
            if page[:5] != b"\x7fELF\x02":
                continue
            at, size, n = struct.unpack_from("<Q", page, 32)[0], *struct.unpack_from("<HH", page, 54)
            heads = [struct.unpack_from("<IIQQQQQQ", page, at + i * size) for i in range(n) if at + (i + 1) * size <= PAGE]
            shift = 0 if any(h[0] == 1 and h[3] >= b for h in heads) else b
            ends[b] = max((shift + h[3] + h[6] for h in heads if h[0] == 1), default=b)
        return [(lo, hi, label, base) if label[0] != "/" or lo < ends.get(base, lo + 1) else (lo, hi, "anonymous memory", lo)
                for lo, hi, label, base in wanted]

    @property
    def size(self):
        return sum(len(r[2]) for r in self.regions)

    def region(self, pid, addr):
        return self.regions[bs.bisect_right(self.keys, (pid, addr)) - 1]

    def __contains__(self, key):
        i = bs.bisect_right(self.keys, key) - 1
        return i >= 0 and self.regions[i][0] == key[0] and key[1] - self.regions[i][1] <= len(self.regions[i][2]) - BLOCK

    def read(self, pid, addr, n):
        _, lo, data, _, _ = self.region(pid, addr)
        return data[addr - lo:addr - lo + n]

    def blocks(self, every=False):
        """The random-looking blocks: side by side, or with every, also those that overlap."""
        for pid, lo, data, _, _ in self.regions:
            for p in range(0, len(data), PAGE):
                page = data[p:p + PAGE]
                if page != ZERO:
                    i = 0
                    while i <= len(page) - BLOCK:
                        b = page[i:i + BLOCK]
                        if random_looking(b):
                            yield pid, lo + p + i, b
                            i += 8 if every else BLOCK
                        else:
                            i += 8


def random_looking(b):
    if len(set(b)) < 12 or all(32 <= c < 127 for c in b):
        return False
    a, c = struct.unpack("<QQ", b)
    return a >> 47 != 0 and c >> 47 != 0  # neither half is a small number or an address


def counters(before, after):
    """Words that went up a little between two copies of the same process, as (pid, address, size)."""
    for pid, lo, data, _, _ in before.regions:
        now = after.read(pid, lo, len(data)) if (pid, lo) in after.keys else b""
        for p in range(0, min(len(data), len(now)), PAGE):
            if data[p:p + PAGE] == now[p:p + PAGE]:
                continue
            for i in range(p, min(p + PAGE, len(now) - 7), 8):
                if data[i:i + 8] == now[i:i + 8]:
                    continue
                (x,), (y,) = struct.unpack("<Q", data[i:i + 8]), struct.unpack("<Q", now[i:i + 8])
                if x < 1 << 32 and 0 < y - x <= 4096:
                    yield pid, lo + i
                elif x >> 32 == y >> 32 and 0 < (y - x) <= 4096 and x >> 32 < 1 << 16:
                    yield pid, lo + i
                elif x & 0xffffffff == y & 0xffffffff and 0 < (y >> 32) - (x >> 32) <= 4096 and y >> 32 < 1 << 24:
                    yield pid, lo + i + 4


def candidates(paused, fresh, after):
    """Runs of neighbouring blocks [(pid, address, kind)], the likeliest first: runs that changed while the app
    made values, then the longest."""
    known = {b for _, _, b in fresh.blocks(every=True)}
    found = {(pid, a): "random" for pid, a, b in paused.blocks() if b not in known}
    changed = {k for k in found if k[0] in after.procs and k in after and after.read(*k, BLOCK) != paused.read(*k, BLOCK)}
    for pid, a in counters(paused, after):
        at = a & ~(BLOCK - 1)
        cover = [(pid, x) for x in (at, at - 8, at + 8) if found.get((pid, x)) == "random" and x <= a < x + BLOCK]
        if not cover:  # a block of its own; it may overlap a random-looking one, which write() allows
            found.setdefault((pid, at), a - at)
            cover = [(pid, at)]
        changed.update(cover)
    runs = []
    for (pid, a), kind in sorted(found.items()):
        if runs and runs[-1][-1][0] == pid and a - runs[-1][-1][1] <= NEAR:
            runs[-1].append((pid, a, kind))
        else:
            runs.append([(pid, a, kind)])
    return sorted(runs, key=lambda r: (any(b[:2] in changed for b in r), sum(b[2] == "random" for b in r)), reverse=True)


def flip(memory, block):
    pid, a, kind = block
    b = bytearray(memory.read(pid, a, BLOCK))
    if kind == "random":
        for i in (1, 5, 9, 13):
            b[i] ^= 0x10
    else:
        b[kind] ^= 1
    return bytes(b)


def write(cluster, m, memory, changes):
    """changes: {(pid, address): 16 bytes}. Whole pages are written, so the machine must still be paused.
    Only the bits that differ are changed, so blocks may overlap."""
    pages = {}
    for (pid, a), new in changes.items():
        page = a & ~(PAGE - 1)
        buf = pages.setdefault((pid, page), bytearray(memory.read(pid, page, PAGE)))
        for i, (x, y) in enumerate(zip(memory.read(pid, a, BLOCK), new), a - page):
            buf[i] ^= x ^ y
    runs, body = [], b""
    for n, ((pid, page), buf) in enumerate(sorted(pages.items())):
        body += buf
        if runs and runs[-1][0] == pid and runs[-1][1] + runs[-1][3] == page // PAGE:
            runs[-1][3] += 1
        else:
            runs.append([pid, page // PAGE, n, 1])
    text = "".join("R %d %d %d %d\n" % tuple(r) for r in runs) + "E\n" + base64.encodebytes(body).decode()
    out = cluster.sh(m, 'T=/tmp/.tc; while read a p s k c && [ "$a" = R ]; do echo $p $s $k $c; done >$T.r; base64 -d >$T.b\n'
                     'while read p s k c; do dd if=$T.b of=/proc/$p/mem bs=4096 skip=$k seek=$s count=$c conv=notrunc 2>/dev/null'
                     ' || echo bad; done <$T.r; rm -f $T.r $T.b', stdin=text)
    if out.strip():
        raise CouldNotTest("could not write to the memory of the app in a fork")


def fresh_bytes(old, gentle=False):
    """New random bytes in place of old ones. 4-byte words that hold a small number are kept: they are positions
    and lengths that live beside random state, and an app that finds nonsense there stops. Gentle also keeps the first and last 4 bits of each 8-byte word, where
    language runtimes mark what kind of value the word holds."""
    new = bytearray(os.urandom(BLOCK))
    if gentle:
        for i in (0, 8):
            new[i] = new[i] & 0xF0 | old[i] & 0x0F
            new[i + 7] = new[i + 7] & 0x0F | old[i + 7] & 0xF0
    for i in range(0, BLOCK, 4):
        if int.from_bytes(old[i:i + 4], "little") < 1 << 16:
            new[i:i + 4] = old[i:i + 4]
    return bytes(new)
