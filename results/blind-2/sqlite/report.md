# Twin Check report: check-sqlite

## sqlite

SQLite hex(randomblob(16)), the documented way to make globally unique IDs (second blind test)

**FAIL: clones repeat values**

up to 20 of 20 values shared between clones, in the same order; none between fresh boots.

First value from each machine:

| Machine | First value |
|---|---|
| Clone 1 | `F8C6E7FD97D9EC79216107A127F89886` |
| Clone 2 | `F8C6E7FD97D9EC79216107A127F89886` |
| Fresh boot 1 | `22AE81C29DDB9C408CB196D9FE6E4DB7` |
| Fresh boot 2 | `9B496D73135964814880A9DA7782FD67` |

### Where it comes from

**The bisect worked.** Read 0.3 MB of the app's writable memory (0 MB skipped as too large), 3041 candidate blocks, 64 throwaway forks, 22.8 s.

- Process `sqlite3 /tmp/app.db` (pid 3), `/usr/bin/sqlite3` + `0x1139c8`: 8 blocks within 136 bytes (7 random-looking, 1 counter-like), part of a run of 136 bytes

Changing only these blocks changes the values.
Of 3041 candidate blocks, 3034 were settled by experiment, 7 could not be tested, and 0 were not reached.
Outside the group, no settled block changes the values.

**Could not test** (changing them stops the app, so they are not ruled out):

- `/usr/bin/sqlite3 + 0x113f90 (pid 3)`
- `anonymous + 0x27ab0 (pid 3)`
- `anonymous + 0x278b0 (pid 3)`
- `anonymous + 0x273b0 (pid 3)`
- `anonymous + 0x27430 (pid 3)`
- `anonymous + 0x26d30 (pid 3)`
- `anonymous + 0x1c840 (pid 3)`

### After the demonstration fix

**PASS: no repeats found in the values tested**

0 of 20 values shared between clones.

- Values given before the fresh bytes were written: 0
- First value, clone 1: `E31B6E527177B6F2DE88F5A9D9AA5479`
- First value, clone 2: `66D13828737BBB319EA0248567E5FA77`

This is a demonstration, not a production patch.

Took 45 s. Lowest free host memory: 2.87 GB.
