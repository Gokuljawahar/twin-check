# Twin Check report: repeat-redis

## redis

Redis ACL GENPASS, the command that generates passwords

**FAIL: clones repeat values**

up to 20 of 20 values shared between clones, in the same order; none between fresh boots.

First value from each machine:

| Machine | First value |
|---|---|
| Clone 1 | `81c9d7450d938a68762757d4b2afa62102af99bfae005fcddfefb73806688fd7` |
| Clone 2 | `81c9d7450d938a68762757d4b2afa62102af99bfae005fcddfefb73806688fd7` |
| Fresh boot 1 | `f94edf276adacf4e114ac73b3aa7caad66c63c7b4f93a53d3e302cc2e26086be` |
| Fresh boot 2 | `6c16df9dad68a75cfc331cd6bc6564fa83f4f11a365943d7ded8e4af97de7738` |

Also the same in both clones, made before the capture: `run_id:b413874b04f1d0f43feac7dd1145b43773449c73`

### Where it comes from

**The bisect worked.** Read 24.6 MB of the app's writable memory (0 MB skipped as too large), 683 candidate blocks, 68 throwaway forks, 37.9 s.

- Process `redis-server *:6379` (pid 2), `/usr/local/bin/redis-server` + `0x3a1f40`: 5 blocks within 96 bytes (1 counter-like, 4 random-looking), part of a run of 96 bytes

Changing only these blocks changes the values.
Of 683 candidate blocks, 680 were settled by experiment, 3 could not be tested, and 0 were not reached.
Outside the group, no settled block changes the values.

**Could not test** (changing them stops the app, so they are not ruled out):

- `/usr/local/bin/redis-server + 0x39dee0 (pid 2)`
- `anonymous + 0x60f890 (pid 2)`
- `anonymous + 0x1b4a0 (pid 2)`

### After the demonstration fix

**PASS: no repeats found in the values tested**

0 of 20 values shared between clones.

- Values given before the fresh bytes were written: 0
- keys and values unchanged: yes
- writes and reads work: yes
- saved file loads in a second Redis with the same data: yes
- Still the same in both clones: `run_id:b413874b04f1d0f43feac7dd1145b43773449c73`
- First value, clone 1: `27ace8a8cbd36ef6da0dfd51d6fbffa4e6db7e3e0cb211baccae3eefa420cac5`
- First value, clone 2: `e0863fdb271be771c8da3dd6e980e1865cb1ab0956cecf85c66a9b2ff2bdd22e`

This is a demonstration, not a production patch.

Took 64 s. Lowest free host memory: 2.40 GB.

## redis

Redis ACL GENPASS, the command that generates passwords

**FAIL: clones repeat values**

up to 20 of 20 values shared between clones, in the same order; none between fresh boots.

First value from each machine:

| Machine | First value |
|---|---|
| Clone 1 | `f4d229c7ff28e6581f94dcb29ace4de5205c6b31d3299266884eb3469000cf30` |
| Clone 2 | `f4d229c7ff28e6581f94dcb29ace4de5205c6b31d3299266884eb3469000cf30` |
| Fresh boot 1 | `44759afc8e0a0818d3b8dd93496af8e1406e47dcd1ce35f7302741e5ec31d14b` |
| Fresh boot 2 | `3779c2088bb403695c2cb491187940b06dbb22a818619ab62e6120a58c9f48f3` |

Also the same in both clones, made before the capture: `run_id:824d87dfa51317dcb7169eee9afead588d759aec`

### Where it comes from

**The bisect worked.** Read 24.6 MB of the app's writable memory (0 MB skipped as too large), 668 candidate blocks, 68 throwaway forks, 33.8 s.

- Process `redis-server *:6379` (pid 2), `/usr/local/bin/redis-server` + `0x3a1f40`: 5 blocks within 96 bytes (1 counter-like, 4 random-looking), part of a run of 96 bytes

Changing only these blocks changes the values.
Of 668 candidate blocks, 664 were settled by experiment, 4 could not be tested, and 0 were not reached.
Outside the group, no settled block changes the values.

**Could not test** (changing them stops the app, so they are not ruled out):

- `anonymous + 0x408320 (pid 2)`
- `/usr/local/bin/redis-server + 0x39dee0 (pid 2)`
- `anonymous + 0x60f890 (pid 2)`
- `anonymous + 0x864a0 (pid 2)`

### After the demonstration fix

**PASS: no repeats found in the values tested**

0 of 20 values shared between clones.

- Values given before the fresh bytes were written: 0
- keys and values unchanged: yes
- writes and reads work: yes
- saved file loads in a second Redis with the same data: yes
- Still the same in both clones: `run_id:824d87dfa51317dcb7169eee9afead588d759aec`
- First value, clone 1: `3d0ab6613ecb406e914abb1e1e9dbb5c7a708f6ee7f7f8de8ec9c5a842fb39e4`
- First value, clone 2: `b0f019f7bd225e9be40b2c07c8385cae7b1daaaddfadd900ec203d88fc8b4acd`

This is a demonstration, not a production patch.

Took 58 s. Lowest free host memory: 2.54 GB.

## redis

Redis ACL GENPASS, the command that generates passwords

**FAIL: clones repeat values**

up to 20 of 20 values shared between clones, in the same order; none between fresh boots.

First value from each machine:

| Machine | First value |
|---|---|
| Clone 1 | `6c7e56f14122c16e35f3566ffe56e60fc9eb3dc41777004e2c06bffde3858802` |
| Clone 2 | `6c7e56f14122c16e35f3566ffe56e60fc9eb3dc41777004e2c06bffde3858802` |
| Fresh boot 1 | `532a75638cc595375bac565bfdd7450ea86a4e7825093c064dd0b973e6dcac81` |
| Fresh boot 2 | `63102b1e4677849a57817a269b0a95e423283007548505ecafa25d18fb9a774c` |

Also the same in both clones, made before the capture: `run_id:91b613abe542c07417dd9e2f0976f4e63b74be42`

### Where it comes from

**The bisect worked.** Read 24.6 MB of the app's writable memory (0 MB skipped as too large), 689 candidate blocks, 66 throwaway forks, 34.2 s.

- Process `redis-server *:6379` (pid 2), `/usr/local/bin/redis-server` + `0x3a1f40`: 5 blocks within 96 bytes (1 counter-like, 4 random-looking), part of a run of 96 bytes

Changing only these blocks changes the values.
Of 689 candidate blocks, 686 were settled by experiment, 3 could not be tested, and 0 were not reached.
Outside the group, no settled block changes the values.

**Could not test** (changing them stops the app, so they are not ruled out):

- `/usr/local/bin/redis-server + 0x39dee0 (pid 2)`
- `anonymous + 0x60f890 (pid 2)`
- `anonymous + 0x864a0 (pid 2)`

### After the demonstration fix

**PASS: no repeats found in the values tested**

0 of 20 values shared between clones.

- Values given before the fresh bytes were written: 0
- keys and values unchanged: yes
- writes and reads work: yes
- saved file loads in a second Redis with the same data: yes
- Still the same in both clones: `run_id:91b613abe542c07417dd9e2f0976f4e63b74be42`
- First value, clone 1: `2ac419c9c8c25243a7f165f776fe090741f98bfa6fc6b63835a04e3fd6848599`
- First value, clone 2: `67e5f3b9e947bdff97e1615d6fbbb5cc2209c58cf18ac5d314f2679bd7564055`

This is a demonstration, not a production patch.

Took 59 s. Lowest free host memory: 2.76 GB.

## redis

Redis ACL GENPASS, the command that generates passwords

**FAIL: clones repeat values**

up to 20 of 20 values shared between clones, in the same order; none between fresh boots.

First value from each machine:

| Machine | First value |
|---|---|
| Clone 1 | `4ef24d636b2986fa3ce49c618d0f9779613a00551b611d48105b13f070aac931` |
| Clone 2 | `4ef24d636b2986fa3ce49c618d0f9779613a00551b611d48105b13f070aac931` |
| Fresh boot 1 | `10b42810ff5f405082f10082fcf474c07ebcf8f00dad911a0f0c2857a31b941b` |
| Fresh boot 2 | `95f546e58e539c7723d05c9087280022131090285822599a05c717c957c63bfe` |

Also the same in both clones, made before the capture: `run_id:db9ddfbfc1a2a6093721e6950cb2ee4f6eb0c088`

### Where it comes from

**The bisect worked.** Read 24.6 MB of the app's writable memory (0 MB skipped as too large), 675 candidate blocks, 66 throwaway forks, 33.2 s.

- Process `redis-server *:6379` (pid 2), `/usr/local/bin/redis-server` + `0x3a1f40`: 5 blocks within 96 bytes (1 counter-like, 4 random-looking), part of a run of 96 bytes

Changing only these blocks changes the values.
Of 675 candidate blocks, 672 were settled by experiment, 3 could not be tested, and 0 were not reached.
Outside the group, no settled block changes the values.

**Could not test** (changing them stops the app, so they are not ruled out):

- `/usr/local/bin/redis-server + 0x39dee0 (pid 2)`
- `anonymous + 0x60f890 (pid 2)`
- `anonymous + 0x864a0 (pid 2)`

### After the demonstration fix

**PASS: no repeats found in the values tested**

0 of 20 values shared between clones.

- Values given before the fresh bytes were written: 0
- keys and values unchanged: yes
- writes and reads work: yes
- saved file loads in a second Redis with the same data: yes
- Still the same in both clones: `run_id:db9ddfbfc1a2a6093721e6950cb2ee4f6eb0c088`
- First value, clone 1: `2828166f5a8005f187ac730d799e3865ba3ede51e963ae3a2443b2dd6bf0f851`
- First value, clone 2: `73ffa799749145eb94d63197169d43c947b70a6d0bd44be6a25314cbd38cc943`

This is a demonstration, not a production patch.

Took 57 s. Lowest free host memory: 2.76 GB.

## redis

Redis ACL GENPASS, the command that generates passwords

**FAIL: clones repeat values**

up to 20 of 20 values shared between clones, in the same order; none between fresh boots.

First value from each machine:

| Machine | First value |
|---|---|
| Clone 1 | `b0524de00ea492bf37a8393046db51652f3d03b13c8196220180cf7e1019918b` |
| Clone 2 | `b0524de00ea492bf37a8393046db51652f3d03b13c8196220180cf7e1019918b` |
| Fresh boot 1 | `34d05f7b91d08a38227f59affdebd8cb4d0347ff25740c8632e50f35b5e0de10` |
| Fresh boot 2 | `12e2bc3e03717745ac4747295d8ebd25d04b3c66f736ac2b160e9188d6f36c08` |

Also the same in both clones, made before the capture: `run_id:d4f4a2e2f760c80025291b72b0ff47140a703add`

### Where it comes from

**The bisect worked.** Read 24.6 MB of the app's writable memory (0 MB skipped as too large), 675 candidate blocks, 68 throwaway forks, 38.4 s.

- Process `redis-server *:6379` (pid 2), `/usr/local/bin/redis-server` + `0x3a1f40`: 5 blocks within 96 bytes (1 counter-like, 4 random-looking), part of a run of 96 bytes

Changing only these blocks changes the values.
Of 675 candidate blocks, 672 were settled by experiment, 3 could not be tested, and 0 were not reached.
Outside the group, no settled block changes the values.

**Could not test** (changing them stops the app, so they are not ruled out):

- `/usr/local/bin/redis-server + 0x39dee0 (pid 2)`
- `anonymous + 0x60f890 (pid 2)`
- `anonymous + 0x274a0 (pid 2)`

### After the demonstration fix

**PASS: no repeats found in the values tested**

0 of 20 values shared between clones.

- Values given before the fresh bytes were written: 0
- keys and values unchanged: yes
- writes and reads work: yes
- saved file loads in a second Redis with the same data: yes
- Still the same in both clones: `run_id:d4f4a2e2f760c80025291b72b0ff47140a703add`
- First value, clone 1: `7a22d591a595a0403e7c3995df7f238c51acf0745b9746009dff8eae0fee8404`
- First value, clone 2: `5b0ac85c4322fb5538c622a9ebcb88fb1b740bfb1aec142a442ed8e6a5b43be1`

This is a demonstration, not a production patch.

Took 63 s. Lowest free host memory: 2.62 GB.
