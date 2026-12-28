# Twin Check report: check-rust-small

## rust-small

Rust SmallRng (rand 0.8), in a tiny server of ours

**FAIL: clones repeat values**

up to 20 of 20 values shared between clones, in the same order; none between fresh boots.

First value from each machine:

| Machine | First value |
|---|---|
| Clone 1 | `695a6c06951011c3e2613100ef63d0a7` |
| Clone 2 | `695a6c06951011c3e2613100ef63d0a7` |
| Fresh boot 1 | `92c5b7805d9d0e03b2898d8a4f7e4dfc` |
| Fresh boot 2 | `0324ca8fa8d292a58a337644025aebc4` |

### Where it comes from

**The bisect partly worked.** Read 0.1 MB of the app's writable memory (0 MB skipped as too large), 15 candidate blocks, 14 throwaway forks, 9.3 s.

- Process `/srv/server` (pid 2), `anonymous` + `0xc640`: 1 blocks within 16 bytes (1 random-looking), part of a run of 32 bytes

Changing only these blocks changes the values.
Of 15 candidate blocks, 13 were settled by experiment, 2 could not be tested, and 0 were not reached.
Outside the group, no settled block changes the values.

**Could not test** (changing them stops the app, so they are not ruled out):

- `anonymous + 0xc630 (pid 2)`
- `[heap] + 0x8b0 (pid 2)`

### After the demonstration fix

**FAIL: clones repeat values**

the app stopped giving values after the fix.

- Values given before the fresh bytes were written: 0

This is a demonstration, not a production patch.

Took 29 s. Lowest free host memory: 4.89 GB.
