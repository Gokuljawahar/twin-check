# Twin Check report: check-cpp-mt

## cpp-mt

C++ std::mt19937_64, in a tiny server of ours

**FAIL: clones repeat values**

up to 20 of 20 values shared between clones, in the same order; none between fresh boots.

First value from each machine:

| Machine | First value |
|---|---|
| Clone 1 | `555b3cdab7235315556e12fe632b5783` |
| Clone 2 | `555b3cdab7235315556e12fe632b5783` |
| Fresh boot 1 | `999384f8a685113752d1e9bb5d29e724` |
| Fresh boot 2 | `8dc4c69f604d3897be72ce1e12e5a4c1` |

### Where it comes from

**The bisect worked.** Read 0.3 MB of the app's writable memory (0 MB skipped as too large), 164 candidate blocks, 21 throwaway forks, 9.4 s.

- Process `/srv/server` (pid 2), `/srv/server` + `0xceb90`: 156 blocks within 2496 bytes (155 random-looking, 1 counter-like), part of a run of 2512 bytes

Changing only these blocks changes the values.
Of 164 candidate blocks, 164 were settled by experiment, 0 could not be tested, and 0 were not reached.
Outside the group, no settled block changes the values.

### After the demonstration fix

**PASS: no repeats found in the values tested**

0 of 20 values shared between clones.

- Values given before the fresh bytes were written: 0
- data unchanged: yes
- takes new data: yes
- First value, clone 1: `894720c3022998a8208ce605cb41ed40`
- First value, clone 2: `d1d9ff3e380bd2c6e02971a3b3d21fcf`

This is a demonstration, not a production patch.

Took 30 s. Lowest free host memory: 4.11 GB.
