# Twin Check report: check-ruby-random

## ruby-random

Ruby Random.rand, in a tiny server of ours

**FAIL: clones repeat values**

up to 20 of 20 values shared between clones, in the same order; none between fresh boots.

First value from each machine:

| Machine | First value |
|---|---|
| Clone 1 | `2e39cbf59474ecd1141becc7be7f5a10` |
| Clone 2 | `2e39cbf59474ecd1141becc7be7f5a10` |
| Fresh boot 1 | `2cc6b14dfd508c5edaf736799827a2a3` |
| Fresh boot 2 | `cb7f8ff7dd290ded504427a95d2d13cb` |

### Where it comes from

**The bisect worked.** Read 50.1 MB of the app's writable memory (0 MB skipped as too large), 2426 candidate blocks, 37 throwaway forks, 18.5 s.

- Process `ruby /srv/server.rb` (pid 2), `anonymous memory` + `0x167f058`: 156 blocks within 2488 bytes (155 random-looking, 1 counter-like), part of a run of 2504 bytes

Changing only these blocks changes the values.
Of 2426 candidate blocks, 2426 were settled by experiment, 0 could not be tested, and 0 were not reached.
Outside the group, no settled block changes the values.

### After the demonstration fix

**PASS: no repeats found in the values tested**

0 of 20 values shared between clones.

- Values given before the fresh bytes were written: 0
- data unchanged: yes
- takes new data: yes
- First value, clone 1: `36d2874a3e98f1bf7768ddf17cdc9142`
- First value, clone 2: `ef84c443ad39bc51ba47d7aa52611edd`

This is a demonstration, not a production patch.

Took 43 s. Lowest free host memory: 4.05 GB.
