# Twin Check report: check-go-rand

## go-rand

Go math/rand, the top-level functions, in a tiny server of ours

**FAIL: clones repeat values**

up to 10 of 20 values shared between clones, not all in the same place; none between fresh boots.

First value from each machine:

| Machine | First value |
|---|---|
| Clone 1 | `f21eae89d2bcb3112b8c590785002c89` |
| Clone 2 | `6a47cf98bd7711613c75edb30a627ba2` |
| Fresh boot 1 | `4d826fe4c2f6135cddd4b2b3b37e61b3` |
| Fresh boot 2 | `00fedc327de28551e8645a127d5c3c92` |

### Where it comes from

**The bisect failed.** Read 5.2 MB of the app's writable memory (37 MB skipped as too large), 345 candidate blocks, 2 throwaway forks, 2.8 s.


Not found: two untouched forks gave different values, so there is nothing to compare with.
Of 345 candidate blocks, 0 were settled by experiment, 0 could not be tested, and 345 were not reached.

Took 17 s. Lowest free host memory: 4.09 GB.
