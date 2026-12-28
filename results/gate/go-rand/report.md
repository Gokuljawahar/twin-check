# Twin Check report: check-go-rand

## go-rand

Go math/rand, the top-level functions, in a tiny server of ours

**FAIL: clones repeat values**

up to 8 of 20 values shared between clones, not all in the same place; none between fresh boots.

First value from each machine:

| Machine | First value |
|---|---|
| Clone 1 | `91ab3f3f21e4debb9028cd2f3d3965d6` |
| Clone 2 | `91ab3f3f21e4debb9028cd2f3d3965d6` |
| Fresh boot 1 | `974e868e41a31fe914f224663ff4d38e` |
| Fresh boot 2 | `3d02468e9f17b7e7ef8fc9a5250827f8` |

### Where it comes from

**The bisect failed.** Read 5.2 MB of the app's writable memory (37 MB skipped as too large), 393 candidate blocks, 2 throwaway forks, 2.8 s.


Not found: two untouched forks gave different values, so there is nothing to compare with.
Of 393 candidate blocks, 0 were settled by experiment, 0 could not be tested, and 393 were not reached.

Took 17 s. Lowest free host memory: 4.13 GB.
