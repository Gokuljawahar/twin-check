# Twin Check report: check-couchdb

## couchdb

CouchDB GET /_uuids, the documented source of document IDs (blind test)

**FAIL: clones repeat values**

up to 20 of 20 values shared between clones, in the same order; none between fresh boots.

First value from each machine:

| Machine | First value |
|---|---|
| Clone 1 | `e57cf836f5bfdd393e4eb8fad2001859` |
| Clone 2 | `e57cf836f5bfdd393e4eb8fad2001859` |
| Fresh boot 1 | `7ec756416dbac8f0cb73dcd1e90009b6` |
| Fresh boot 2 | `b54c2c972a5c212d009cf61756000f5e` |

### Where it comes from

**The bisect worked.** Read 59.2 MB of the app's writable memory (42 MB skipped as too large), 40800 candidate blocks, 816 throwaway forks, 617.2 s.

- Process `/opt/couchdb/bin/../erts-16.4.0.9/bin/beam.smp -SDio 16 -zdbbl 32768 -sbwt none -sbwtdcpu none -sbwtdio none -Bd -- -roo` (pid 2), `anonymous` + `0x226b98`: 1 blocks within 16 bytes (1 random-looking), part of a run of 16 bytes

Changing only these blocks changes the values.
Of 40800 candidate blocks, 40707 were settled by experiment, 93 could not be tested, and 0 were not reached.
Outside the group, no settled block changes the values.

**Could not test** (changing them stops the app, so they are not ruled out):

- `anonymous + 0x669da0 (pid 2)`
- `anonymous + 0x6621a0 (pid 2)`
- `anonymous + 0x6621c0 (pid 2)`
- `anonymous + 0x428f20 (pid 2)`
- `anonymous + 0x426470 (pid 2)`
- `anonymous + 0x4262c0 (pid 2)`
- `anonymous + 0x529b0 (pid 2)`
- `anonymous + 0x50b40 (pid 2)`
- `anonymous + 0x50b10 (pid 2)`
- `anonymous + 0x4fb70 (pid 2)`
- `anonymous + 0x1016e8 (pid 2)`
- `anonymous + 0x516e8 (pid 2)`
- `anonymous + 0x516e8 (pid 2)`
- `anonymous + 0x516e8 (pid 2)`
- `anonymous + 0xbab10 (pid 2)`
- `anonymous + 0xfc7f0 (pid 2)`
- `anonymous + 0xba9a0 (pid 2)`
- `anonymous + 0xbaae0 (pid 2)`
- `anonymous + 0xb1f20 (pid 2)`
- `anonymous + 0xb4de0 (pid 2)`
- and 73 more, listed in report.json

### After the demonstration fix

**FAIL: clones repeat values**

up to 1 of 20 values shared between clones, not all in the same place; none between fresh boots.

- Values given before the fresh bytes were written: 0
- First value, clone 1: `e57cf836f5bfdd393e4eb8fad2002396`
- First value, clone 2: `e57cf836f5bfdd393e4eb8fad2002396`

This is a demonstration, not a production patch.

Took 659 s. Lowest free host memory: 2.08 GB.
