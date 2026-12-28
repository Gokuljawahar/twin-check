# Twin Check report: check-python-random

## python-random

Known fail: Python random, not meant for secrets

**FAIL: clones repeat values**

up to 20 of 20 values shared between clones, in the same order; none between fresh boots.

First value from each machine:

| Machine | First value |
|---|---|
| Clone 1 | `7909ab02b58f879270efd9b5ed68f5a9` |
| Clone 2 | `7909ab02b58f879270efd9b5ed68f5a9` |
| Fresh boot 1 | `757f3041bcfa0ba92a68b19a4e3e9ca7` |
| Fresh boot 2 | `0d84eede618ae67002557baf6cfed1d4` |

### Where it comes from

**The bisect worked.** Read 11.8 MB of the app's writable memory (0 MB skipped as too large), 6627 candidate blocks, 684 throwaway forks, 286.6 s.

- Process `python -c import socketserver as s,http.server as h,random,secrets class H(h.BaseHTTPRequestHandler):  def do_GET(q):` (pid 2), `anonymous memory` + `0x3b5b0`: 8 blocks within 128 bytes (8 random-looking), part of a run of 2496 bytes

Changing only these blocks changes the values.
Of 6627 candidate blocks, 6555 were settled by experiment, 72 could not be tested, and 0 were not reached.
Outside the group, no settled block changes the values.

**Could not test** (changing them stops the app, so they are not ruled out):

- `anonymous memory + 0x108640 (pid 2)`
- `anonymous memory + 0x108650 (pid 2)`
- `[heap] + 0x57c0 (pid 2)`
- `/usr/lib/libcrypto.so.3 + 0x4ed690 (pid 2)`
- `anonymous + 0x266d8 (pid 2)`
- `anonymous + 0x2b930 (pid 2)`
- `anonymous + 0xcf130 (pid 2)`
- `anonymous + 0xcf070 (pid 2)`
- `anonymous + 0xceff0 (pid 2)`
- `anonymous + 0xcef70 (pid 2)`
- `anonymous + 0xceeb0 (pid 2)`
- `anonymous + 0xcee70 (pid 2)`
- `anonymous + 0xcedf0 (pid 2)`
- `anonymous + 0xced30 (pid 2)`
- `anonymous + 0xcedb0 (pid 2)`
- `anonymous + 0xc49b0 (pid 2)`
- `anonymous + 0xc07f0 (pid 2)`
- `anonymous + 0xc0730 (pid 2)`
- `anonymous + 0xda000 (pid 2)`
- `anonymous memory + 0x60fe0 (pid 2)`
- and 52 more, listed in report.json

### After the demonstration fix

**PASS: no repeats found in the values tested**

0 of 20 values shared between clones.

- Values given before the fresh bytes were written: 0
- First value, clone 1: `990d033ac795aff58a6e9d89094f28c6`
- First value, clone 2: `a402ddd3c03e6820289d41b31599e861`

This is a demonstration, not a production patch.

Took 312 s. Lowest free host memory: 2.49 GB.
