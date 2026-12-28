# Twin Check report: demo

## python-secrets

Known pass: Python secrets, which asks the kernel each time

**PASS: no repeats found in the values tested**

0 of 20 values shared between clones.

First value from each machine:

| Machine | First value |
|---|---|
| Clone 1 | `8aafe976f39fb872010ce80f02b8f7af` |
| Clone 2 | `982a0f7fd5e327a418c6bbcf71e3f1cc` |
| Fresh boot 1 | `11f85b248f24c52695279a4c2090bc48` |
| Fresh boot 2 | `7ccb74fdc8e3f300443a5545df7fc2bc` |

Took 22 s. Lowest free host memory: 2.42 GB.

## python-random

Known fail: Python random, not meant for secrets

**FAIL: clones repeat values**

up to 20 of 20 values shared between clones, in the same order; none between fresh boots.

First value from each machine:

| Machine | First value |
|---|---|
| Clone 1 | `065844dbadc8e572f0fa3f5c4b58a477` |
| Clone 2 | `065844dbadc8e572f0fa3f5c4b58a477` |
| Fresh boot 1 | `ee78fe261cba6eda00dfd672aa07344e` |
| Fresh boot 2 | `c112a0a41dc7ed4e1f01c0c4a23ce03d` |

Took 18 s. Lowest free host memory: 2.42 GB.

## redis

Redis ACL GENPASS, the command that generates passwords

**FAIL: clones repeat values**

up to 20 of 20 values shared between clones, in the same order; none between fresh boots.

First value from each machine:

| Machine | First value |
|---|---|
| Clone 1 | `d8b7fddd4803ae7d00c1e9ec06d5113e1a176acfb08d2e7b05ada3647e729492` |
| Clone 2 | `d8b7fddd4803ae7d00c1e9ec06d5113e1a176acfb08d2e7b05ada3647e729492` |
| Fresh boot 1 | `dcaa7bf4b57344d30fb7e7510de340ae6ccd5056682be8a1009d66e5e1c9b878` |
| Fresh boot 2 | `34ecac330d5db145bf8c5cc5c0678633454617b1338e97391d3d5f95bdd8af8e` |

Also the same in both clones, made before the capture: `run_id:3747b13bcef45d578d2d04920aa84a2b2b53bc7c`

### Where it comes from

**The bisect worked.** Read 24.6 MB of the app's writable memory (0 MB skipped as too large), 529 candidate blocks, 69 throwaway forks, 34.9 s.

- Process `redis-server *:6379` (pid 2), `/usr/local/bin/redis-server` + `0x3a1f40`: 5 blocks within 96 bytes (1 counter-like, 4 random-looking), part of a run of 96 bytes

Changing only these blocks changes the values.
Of 529 candidate blocks, 524 were settled by experiment, 5 could not be tested, and 0 were not reached.
Outside the group, no settled block changes the values.

**Could not test** (changing them stops the app, so they are not ruled out):

- `anonymous + 0x441930 (pid 2)`
- `anonymous + 0x408320 (pid 2)`
- `anonymous + 0x60f890 (pid 2)`
- `/usr/local/bin/redis-server + 0x39dee0 (pid 2)`
- `anonymous + 0x6d4a0 (pid 2)`

### After the demonstration fix

**PASS: no repeats found in the values tested**

0 of 20 values shared between clones.

- Values given before the fresh bytes were written: 0
- keys and values unchanged: yes
- writes and reads work: yes
- saved file loads in a second Redis with the same data: yes
- Still the same in both clones: `run_id:3747b13bcef45d578d2d04920aa84a2b2b53bc7c`
- First value, clone 1: `bd8133498937a924679f2dcf3614bdeaeade0e90096ef1633b879925837987ca`
- First value, clone 2: `a5ec568c1bc10cd6a3eef17d7936951cd4233cafe820906f60fd2366ee7ec4ed`

This is a demonstration, not a production patch.

Took 57 s. Lowest free host memory: 2.45 GB.

## node-uuid

Node crypto.randomUUID() in a small test server of ours (detection only)

**FAIL: clones repeat values**

up to 20 of 20 values shared between clones, in the same order; none between fresh boots.

First value from each machine:

| Machine | First value |
|---|---|
| Clone 1 | `eee1ea7a-9c5b-4f1f-a0fb-8f8656541f17` |
| Clone 2 | `eee1ea7a-9c5b-4f1f-a0fb-8f8656541f17` |
| Fresh boot 1 | `ef784957-5945-481a-b8e9-11141434a231` |
| Fresh boot 2 | `aabf3631-95bb-44ee-8fa1-806f0a9ddbef` |

Took 16 s. Lowest free host memory: 2.20 GB.
