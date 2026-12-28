# Twin Check report: repeat-redis

## redis

Redis ACL GENPASS, the command that generates passwords

**FAIL: clones repeat values**

up to 20 of 20 values shared between clones, in the same order; none between fresh boots.

First value from each machine:

| Machine | First value |
|---|---|
| Clone 1 | `e8fb2089e2b7a09bec45788fc8f61059fe875fd3669d900feeac37419059b593` |
| Clone 2 | `e8fb2089e2b7a09bec45788fc8f61059fe875fd3669d900feeac37419059b593` |
| Fresh boot 1 | `596faca0175487fa8ea73aacb04975560a2d3e9dba03d899c8b73a3aa101194a` |
| Fresh boot 2 | `d97c3c531e9353145180c95b3074a9c3aa6f10b7f655c2a9b93fbb2fb7fb2a08` |

Also the same in both clones, made before the capture: `run_id:76640283fa5786feb253cbe00ae089130d13e73b`

### Where it comes from

**The bisect worked.** Read 24.6 MB of the app's writable memory (0 MB skipped as too large), 531 candidate blocks, 59 throwaway forks, 31.7 s.

- Process `redis-server *:6379` (pid 2), `/usr/local/bin/redis-server` + `0x3a1f40`: 5 blocks within 96 bytes (1 counter-like, 4 random-looking), part of a run of 96 bytes

Changing only these blocks changes the values.
Of 531 candidate blocks, 528 were settled by experiment, 3 could not be tested, and 0 were not reached.
Outside the group, no settled block changes the values.

**Could not test** (changing them stops the app, so they are not ruled out):

- `anonymous + 0x60f890 (pid 2)`
- `/usr/local/bin/redis-server + 0x39dee0 (pid 2)`
- `anonymous + 0x864a0 (pid 2)`

### After the demonstration fix

**PASS: no repeats found in the values tested**

0 of 20 values shared between clones.

- Values given before the fresh bytes were written: 0
- keys and values unchanged: yes
- writes and reads work: yes
- saved file loads in a second Redis with the same data: yes
- Still the same in both clones: `run_id:76640283fa5786feb253cbe00ae089130d13e73b`
- First value, clone 1: `3f19858e42acb4e3fc4946c717e370cd561ff85a7647fe0d0c96e1e13c70fade`
- First value, clone 2: `4b896939ea54e2253e99fa4bee18b1873d438ce688ae2b5720adb2ab2599331d`

This is a demonstration, not a production patch.

Took 61 s. Lowest free host memory: 2.49 GB.

## redis

Redis ACL GENPASS, the command that generates passwords

**FAIL: clones repeat values**

up to 20 of 20 values shared between clones, in the same order; none between fresh boots.

First value from each machine:

| Machine | First value |
|---|---|
| Clone 1 | `ac49202bdf188f4db228f304407b17511e434587e68b3b1ca381505a3d472afc` |
| Clone 2 | `ac49202bdf188f4db228f304407b17511e434587e68b3b1ca381505a3d472afc` |
| Fresh boot 1 | `9df5be17b434eaac9abb88430d191cc3cb901646d8d1321abe95d122503e5530` |
| Fresh boot 2 | `64909fb6194224c135fd5c25527c3dae902309d1cfecc1f7041e1ec0dadb5813` |

Also the same in both clones, made before the capture: `run_id:c127ff3b1eccebda2267fed8a9e501648a5a471f`

### Where it comes from

**The bisect worked.** Read 24.6 MB of the app's writable memory (0 MB skipped as too large), 537 candidate blocks, 59 throwaway forks, 34.9 s.

- Process `redis-server *:6379` (pid 2), `/usr/local/bin/redis-server` + `0x3a1f40`: 5 blocks within 96 bytes (1 counter-like, 4 random-looking), part of a run of 96 bytes

Changing only these blocks changes the values.
Of 537 candidate blocks, 534 were settled by experiment, 3 could not be tested, and 0 were not reached.
Outside the group, no settled block changes the values.

**Could not test** (changing them stops the app, so they are not ruled out):

- `anonymous + 0x60f890 (pid 2)`
- `/usr/local/bin/redis-server + 0x39dee0 (pid 2)`
- `anonymous + 0x864a0 (pid 2)`

### After the demonstration fix

**PASS: no repeats found in the values tested**

0 of 20 values shared between clones.

- Values given before the fresh bytes were written: 0
- keys and values unchanged: yes
- writes and reads work: yes
- saved file loads in a second Redis with the same data: yes
- Still the same in both clones: `run_id:c127ff3b1eccebda2267fed8a9e501648a5a471f`
- First value, clone 1: `a32b0097a9d10cc081dfbd529fe393f1c5b9be0ade34b25d6cb7ae5c689b8b6d`
- First value, clone 2: `7b20dd0fae319b932cf110d963b5e2717db3ca2a860f7d16174180b0590917f1`

This is a demonstration, not a production patch.

Took 58 s. Lowest free host memory: 2.44 GB.

## redis

Redis ACL GENPASS, the command that generates passwords

**FAIL: clones repeat values**

up to 20 of 20 values shared between clones, in the same order; none between fresh boots.

First value from each machine:

| Machine | First value |
|---|---|
| Clone 1 | `eadf8339860c4795dc8ac9a518fe218fe085e749fd9d7b773976847d71c6d7bd` |
| Clone 2 | `eadf8339860c4795dc8ac9a518fe218fe085e749fd9d7b773976847d71c6d7bd` |
| Fresh boot 1 | `dc34f7b8f643898277e39ea4673154562d2214ecf22ffda5c80fca2b8a8f56e8` |
| Fresh boot 2 | `d8a4ae35e50e58825ca441b4f5d29aedb4b2ec1bb639b1b1b8659e3422071cb4` |

Also the same in both clones, made before the capture: `run_id:d905192723b7cd60e2dcd3a74376c78634b18c34`

### Where it comes from

**The bisect worked.** Read 24.6 MB of the app's writable memory (0 MB skipped as too large), 539 candidate blocks, 59 throwaway forks, 31.6 s.

- Process `redis-server *:6379` (pid 2), `/usr/local/bin/redis-server` + `0x3a1f40`: 5 blocks within 96 bytes (1 counter-like, 4 random-looking), part of a run of 96 bytes

Changing only these blocks changes the values.
Of 539 candidate blocks, 536 were settled by experiment, 3 could not be tested, and 0 were not reached.
Outside the group, no settled block changes the values.

**Could not test** (changing them stops the app, so they are not ruled out):

- `anonymous + 0x60f890 (pid 2)`
- `/usr/local/bin/redis-server + 0x39dee0 (pid 2)`
- `anonymous + 0x324a0 (pid 2)`

### After the demonstration fix

**PASS: no repeats found in the values tested**

0 of 20 values shared between clones.

- Values given before the fresh bytes were written: 0
- keys and values unchanged: yes
- writes and reads work: yes
- saved file loads in a second Redis with the same data: yes
- Still the same in both clones: `run_id:d905192723b7cd60e2dcd3a74376c78634b18c34`
- First value, clone 1: `be7d6787755edb9705252d09921b25fdf22354b28d17fe968660cd80acb308d4`
- First value, clone 2: `3d42ecbd8ea3175fa4c1d6fd31ff7518178845e6e25d2290a7a33f7ba9c17819`

This is a demonstration, not a production patch.

Took 55 s. Lowest free host memory: 2.67 GB.

## redis

Redis ACL GENPASS, the command that generates passwords

**FAIL: clones repeat values**

up to 20 of 20 values shared between clones, in the same order; none between fresh boots.

First value from each machine:

| Machine | First value |
|---|---|
| Clone 1 | `fac3c4e9f00104738af7aeaedb3533a177d4bd8de011689b755abf61d28c6dbf` |
| Clone 2 | `fac3c4e9f00104738af7aeaedb3533a177d4bd8de011689b755abf61d28c6dbf` |
| Fresh boot 1 | `e3560f80ae226ae762f47829c70ab0655ea96fed62ed483bb8412497ec88db83` |
| Fresh boot 2 | `9d1ee0116aea8a9bf105c2ae7f7868ca98d1e331e0d6052b6709095d014bc015` |

Also the same in both clones, made before the capture: `run_id:f7687398f9d0d181ca9567d21574ed849559c820`

### Where it comes from

**The bisect worked.** Read 24.6 MB of the app's writable memory (0 MB skipped as too large), 540 candidate blocks, 67 throwaway forks, 36.7 s.

- Process `redis-server *:6379` (pid 2), `/usr/local/bin/redis-server` + `0x3a1f40`: 5 blocks within 96 bytes (1 counter-like, 4 random-looking), part of a run of 96 bytes

Changing only these blocks changes the values.
Of 540 candidate blocks, 536 were settled by experiment, 4 could not be tested, and 0 were not reached.
Outside the group, no settled block changes the values.

**Could not test** (changing them stops the app, so they are not ruled out):

- `anonymous + 0x441880 (pid 2)`
- `anonymous + 0x60f890 (pid 2)`
- `/usr/local/bin/redis-server + 0x39dee0 (pid 2)`
- `anonymous + 0x864a0 (pid 2)`

### After the demonstration fix

**PASS: no repeats found in the values tested**

0 of 20 values shared between clones.

- Values given before the fresh bytes were written: 0
- keys and values unchanged: yes
- writes and reads work: yes
- saved file loads in a second Redis with the same data: yes
- Still the same in both clones: `run_id:f7687398f9d0d181ca9567d21574ed849559c820`
- First value, clone 1: `c57f1d72dee5c8579f9704188878c9d405f5180669c3547a03d0e7570670ddb6`
- First value, clone 2: `141f1f0e31c5f457e7de4be7e3b3acc9df7fa04bef82dcd94ba9204799af63a4`

This is a demonstration, not a production patch.

Took 61 s. Lowest free host memory: 2.24 GB.

## redis

Redis ACL GENPASS, the command that generates passwords

**FAIL: clones repeat values**

up to 20 of 20 values shared between clones, in the same order; none between fresh boots.

First value from each machine:

| Machine | First value |
|---|---|
| Clone 1 | `e175a7ffd975f9d245b5a07c2a7b5469d9be3349b10de1d04b5c04b4f37ea5c3` |
| Clone 2 | `e175a7ffd975f9d245b5a07c2a7b5469d9be3349b10de1d04b5c04b4f37ea5c3` |
| Fresh boot 1 | `11783e035673857bff8dceeb4195b02e85c25c54dd911af6d26fbff5b8548acc` |
| Fresh boot 2 | `c618024da77b054ad92edc28f8c50d1bf09e0530607cf88041cc10eb06eddf59` |

Also the same in both clones, made before the capture: `run_id:9503e75de757d558d111c0bcfbd699b81e663961`

### Where it comes from

**The bisect worked.** Read 24.6 MB of the app's writable memory (0 MB skipped as too large), 541 candidate blocks, 67 throwaway forks, 32.8 s.

- Process `redis-server *:6379` (pid 2), `/usr/local/bin/redis-server` + `0x3a1f40`: 5 blocks within 96 bytes (1 counter-like, 4 random-looking), part of a run of 96 bytes

Changing only these blocks changes the values.
Of 541 candidate blocks, 537 were settled by experiment, 4 could not be tested, and 0 were not reached.
Outside the group, no settled block changes the values.

**Could not test** (changing them stops the app, so they are not ruled out):

- `anonymous + 0x408320 (pid 2)`
- `anonymous + 0x60f890 (pid 2)`
- `/usr/local/bin/redis-server + 0x39dee0 (pid 2)`
- `anonymous + 0x864a0 (pid 2)`

### After the demonstration fix

**PASS: no repeats found in the values tested**

0 of 20 values shared between clones.

- Values given before the fresh bytes were written: 0
- keys and values unchanged: yes
- writes and reads work: yes
- saved file loads in a second Redis with the same data: yes
- Still the same in both clones: `run_id:9503e75de757d558d111c0bcfbd699b81e663961`
- First value, clone 1: `bedc700d9354fddebfb6d35ddb59dcc50f93eb8af3dbc1be1f8bddda891b8289`
- First value, clone 2: `4bd7039cf7bd46b087095a5fb2815cc5227cefd4c9a6681122783883c5bd4d7d`

This is a demonstration, not a production patch.

Took 55 s. Lowest free host memory: 2.41 GB.
