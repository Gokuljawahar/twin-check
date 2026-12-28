# Twin Check report: check-rust-small

## rust-small

Rust SmallRng (rand 0.8), in a tiny server of ours

**FAIL: clones repeat values**

up to 20 of 20 values shared between clones, in the same order; none between fresh boots.

First value from each machine:

| Machine | First value |
|---|---|
| Clone 1 | `b75569d1302fe75c69be73c907ede98b` |
| Clone 2 | `b75569d1302fe75c69be73c907ede98b` |
| Fresh boot 1 | `54bca74db6275875865632527e542773` |
| Fresh boot 2 | `95c78266463e7e01577a21e15c7e0479` |

### Where it comes from

**The bisect partly worked.** Read 0.1 MB of the app's writable memory (0 MB skipped as too large), 15 candidate blocks, 14 throwaway forks, 9.6 s.

- Process `/srv/server` (pid 2), `anonymous` + `0xc640`: 1 blocks within 16 bytes (1 random-looking), part of a run of 32 bytes

Changing only these blocks changes the values.
Of 15 candidate blocks, 12 were settled by experiment, 3 could not be tested, and 0 were not reached.
Outside the group, no settled block changes the values.

**Could not test** (changing them stops the app, so they are not ruled out):

- `anonymous + 0xc630 (pid 2)`
- `[heap] + 0x810 (pid 2)`
- `[heap] + 0x840 (pid 2)`

### After the demonstration fix

**FAIL: clones repeat values**

the app stopped giving values after the fix.

- Values given before the fresh bytes were written: 0

This is a demonstration, not a production patch.

Took 30 s. Lowest free host memory: 4.17 GB.
