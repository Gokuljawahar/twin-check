# Twin Check report: demo

## python-secrets

Known pass: Python secrets, which asks the kernel each time

**PASS: no repeats found in the values tested**

0 of 20 values shared between clones.

First value from each machine:

| Machine | First value |
|---|---|
| Clone 1 | `6b63a790ed19b944c98e7b199a638693` |
| Clone 2 | `26cd04026553be5619bd38d2662a1a74` |
| Fresh boot 1 | `5380d04d6059066e145a8382a0838247` |
| Fresh boot 2 | `7ba5dfd38a2353cd5ba04ea8583144bb` |

Took 14 s. Lowest free host memory: 2.97 GB.

## python-random

Known fail: Python random, not meant for secrets

**FAIL: clones repeat values**

up to 20 of 20 values shared between clones, in the same order; none between fresh boots.

First value from each machine:

| Machine | First value |
|---|---|
| Clone 1 | `69e237040a41aaee9d73bcf19e981823` |
| Clone 2 | `69e237040a41aaee9d73bcf19e981823` |
| Fresh boot 1 | `d3bb873120ca44b72caea2ca273b18b4` |
| Fresh boot 2 | `e37a79f970b14b1b55fbc2a2e94cdb20` |

Took 15 s. Lowest free host memory: 2.89 GB.

## redis

Redis ACL GENPASS, the command that generates passwords

**FAIL: clones repeat values**

up to 20 of 20 values shared between clones, in the same order; none between fresh boots.

First value from each machine:

| Machine | First value |
|---|---|
| Clone 1 | `7215ae18e6d946918ff27bd8d737bffb5e9c1349aad06aeb7c320b73b9cd7b9a` |
| Clone 2 | `7215ae18e6d946918ff27bd8d737bffb5e9c1349aad06aeb7c320b73b9cd7b9a` |
| Fresh boot 1 | `37c2d8e173d3a289ec3bbfa009b6033233f947093fe04873a92fb89e9e71abaf` |
| Fresh boot 2 | `80bded2767b8a13dd2ea62ad6ed16e8c8486a5aaa0290c12f4207cdc3a83067b` |

Also the same in both clones, made before the capture: `run_id:c2561d08029580e98de82cfcedc7e7ca9d363816`

### Where it comes from

**The bisect worked.** Read 24.6 MB of the app's writable memory (0 MB skipped as too large), 675 candidate blocks, 72 throwaway forks, 30.8 s.

- Process `redis-server *:6379` (pid 2), `/usr/local/bin/redis-server` + `0x3a1f40`: 5 blocks within 96 bytes (1 counter-like, 4 random-looking), part of a run of 96 bytes

Changing only these blocks changes the values.
Of 675 candidate blocks, 670 were settled by experiment, 5 could not be tested, and 0 were not reached.
Outside the group, no settled block changes the values.

**Could not test** (changing them stops the app, so they are not ruled out):

- `anonymous + 0x408320 (pid 2)`
- `/usr/local/bin/redis-server + 0x39dee0 (pid 2)`
- `anonymous + 0x4418e0 (pid 2)`
- `anonymous + 0x60f890 (pid 2)`
- `anonymous + 0x864a0 (pid 2)`

### After the demonstration fix

**PASS: no repeats found in the values tested**

0 of 20 values shared between clones.

- Values given before the fresh bytes were written: 0
- keys and values unchanged: yes
- writes and reads work: yes
- saved file loads in a second Redis with the same data: yes
- Still the same in both clones: `run_id:c2561d08029580e98de82cfcedc7e7ca9d363816`
- First value, clone 1: `1486ced099b87effb10c80f2a49288913eb3172a52305eee1370e530328a243d`
- First value, clone 2: `718f772be0c1f4bc8799d2c3888a361124d076a767a5fb988b7ccf49f004ca69`

This is a demonstration, not a production patch.

Took 51 s. Lowest free host memory: 2.86 GB.

## node-uuid

Node crypto.randomUUID() in a small test server of ours (detection only)

**FAIL: clones repeat values**

up to 20 of 20 values shared between clones, in the same order; none between fresh boots.

First value from each machine:

| Machine | First value |
|---|---|
| Clone 1 | `6c37cd23-c3a9-4d03-a6f8-f8f68894309e` |
| Clone 2 | `6c37cd23-c3a9-4d03-a6f8-f8f68894309e` |
| Fresh boot 1 | `799a4a41-f055-40b9-879b-ad3a4e1be1e8` |
| Fresh boot 2 | `be64a5b5-d543-40c4-a7f6-93f406b86030` |

Took 14 s. Lowest free host memory: 2.54 GB.
