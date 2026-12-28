# Twin Check report: check-couchdb

## couchdb

CouchDB GET /_uuids, the documented source of document IDs (blind test)

**FAIL: clones repeat values**

up to 20 of 20 values shared between clones, in the same order; none between fresh boots.

First value from each machine:

| Machine | First value |
|---|---|
| Clone 1 | `fab99069b534ab715c08a252cc000f22` |
| Clone 2 | `fab99069b534ab715c08a252cc000f22` |
| Fresh boot 1 | `c2f4ba5b40f050139ee334f908000b8f` |
| Fresh boot 2 | `2b9723c357fb526424baf7ee9300246b` |

### Where it comes from

**The bisect partly worked.** Read 60.5 MB of the app's writable memory (42 MB skipped as too large), 70179 candidate blocks, 901 throwaway forks, 573.6 s.

- Process `/opt/couchdb/bin/../erts-16.4.0.9/bin/beam.smp -SDio 16 -zdbbl 32768 -sbwt none -sbwtdcpu none -sbwtdio none -Bd -- -roo` (pid 2), `anonymous` + `0x138090`: 1 blocks within 16 bytes (1 random-looking), part of a run of 16 bytes

Changing only these blocks changes the values.
Of 70179 candidate blocks, 22082 were settled by experiment, 123 could not be tested, and 47974 were not reached.
Outside the group, no settled block changes the values.

**Could not test** (changing them stops the app, so they are not ruled out):

- `anonymous + 0xdda20 (pid 2)`
- `anonymous + 0xdda50 (pid 2)`
- `anonymous + 0x10e0 (pid 2)`
- `anonymous + 0xdc430 (pid 2)`
- `anonymous + 0xddf20 (pid 2)`
- `anonymous + 0xe6610 (pid 2)`
- `anonymous + 0xdf900 (pid 2)`
- `anonymous + 0xe6d60 (pid 2)`
- `anonymous + 0xe7bd0 (pid 2)`
- `anonymous + 0xe8320 (pid 2)`
- `anonymous + 0xea950 (pid 2)`
- `anonymous + 0x126560 (pid 2)`
- `anonymous + 0x126590 (pid 2)`
- `anonymous + 0xc8a0 (pid 2)`
- `anonymous + 0xa5c0 (pid 2)`
- `anonymous + 0xa6b0 (pid 2)`
- `anonymous + 0x9fe0 (pid 2)`
- `anonymous + 0x9f50 (pid 2)`
- `anonymous + 0x9f20 (pid 2)`
- `anonymous + 0x9c40 (pid 2)`
- and 103 more, listed in report.json

### After the demonstration fix

**FAIL: clones repeat values**

the app stopped giving values after the fix.

- Values given before the fresh bytes were written: 0

This is a demonstration, not a production patch.

Took 611 s. Lowest free host memory: 2.36 GB.
