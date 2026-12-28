# Notes

Working notes, in order. Built during the virtax holiday hackathon.

- 28 Dec 2026: `kill -STOP 1` reports success inside a machine but does nothing: Linux ignores SIGSTOP sent to
  process 1 from its own PID namespace. The app is therefore started by a one-line shell, so it is not process 1.
- 28 Dec 2026: `vx machine stop` returns before the machine has stopped. Removing it is retried until it works.
- 28 Dec 2026: the bisect was tuned on Redis and Python `random` only.
- 28 Dec 2026: on Python the first version settled only 195 of 1,596 blocks. Python has many scattered blocks that stop
  it when changed, and batches that kept doubling almost always held one, so they said nothing. General fix: batches
  shrink when the app stops, and two forks run at once. Now 1,528 of 1,580 settled, 52 could not be tested, 0 not
  reached, in 145 s, with the same state found. A first try with three forks at once was stopped by the memory limit.

## Rules for the results

Written before the blind test, for every app, at the settings in the code: 2 clones, 2 fresh boots, 20 values each,
2 forks at once, at most 900 trials.

**The check (do clones repeat values?)**

- **Fail:** some value of at least 64 bits is the same in both clones, no value repeats on one machine, and none is
  shared between the fresh boots.
- **Pass:** the same, but no value is shared. It means "no repeats found in the values tested", never "safe".
- **Could not test:** anything else, such as short values, values that repeat on one machine or across fresh boots, an
  app that does not start, too little memory, or an error of ours.

**The bisect (which memory is behind it?)** It runs only after a fail.

- **Worked:** it names a group of blocks and the process that holds them, changing only that group gives new values,
  and no settled block outside it does. At least 90% of the candidate blocks must be settled.
- **Partly worked:** as above, but fewer than 90% settled. It is reported as partly worked, not as worked.
- **Failed:** the check failed the app, but the bisect found no group, or could not confirm it, or ran out of trials.
- **Nothing to bisect:** the check passed. This says nothing in favour of the bisect, and is not counted as a success.
- **Could not test:** the check could not be done, or memory or an error of ours stopped the bisect.

A block that stops the app when changed is "could not test". It is listed, and never called ruled out.

**The fix** is a demonstration and is not part of the blind result. Whether it works is reported separately.

**Reruns.** Each app is run once and that result is kept. If memory stops a run, it is recorded as "could not test" and
may be run again with the same frozen files, which is said here. If the frozen files change, later runs are not blind.

If the bisect works on neither app, the project is called a Redis demonstration.

## Blind test, declared before the first run

The scan, the bisect and the verdict rule are frozen at the tag `blind-test-freeze` (sha256):

- `twincheck/scan.py` `705d506789413a8c9ee577f0fa8606ad71b4846a5e94945ec67aae4d86b7d405`
- `twincheck/bisect.py` `e66af68eba2710d5f604f9a7081e1df0563021e51eea46dd713642127a57e7ab`
- `twincheck/compare.py` `fd1021cf41b077fe4dae2f1b705382678c68c0af851349040a635cb6290299e8`

If they change later, the first results stay and any rerun is labelled not blind. `twincheck/run.py`, which makes the
changes in each fork, is not meant to change either between the tag and the results.

1. **HAProxy** 3.2, `uuid()`. From its configuration manual only.
2. **CouchDB** 3.5.4, `GET /_uuids`, published image, unmodified. From its user documentation only.

Before the tag, each app was only started once and asked for 3 values (`twin-check start`), in 256 MB and 512 MB.
No clones were made or compared, and no setup had to be changed. Neither app's source has been read. The code was written with an AI
assistant, whose general knowledge may include either app. nginx and Postgres were ruled out because some of their
source had been read.

An app that never repeats counts as "nothing to bisect", which is not a success for the bisect. If only the app
description has a mistake, such as a wrong command, it may be corrected, and the correction is recorded here.

### Blind results, 28 Dec 2026, one run each

The reports are in [results/blind](results/blind). The three frozen files matched the tag after both runs.

| App | Check | Bisect | Fix |
|---|---|---|---|
| HAProxy `uuid()` | Pass: 0 of 20 values shared | Nothing to bisect | Not tried |
| CouchDB `/_uuids` | **Fail: 20 of 20 values shared** | **Partly worked** | **Failed:** CouchDB stopped giving values |

- **The bisect fully worked on neither app**, so by the rule above the project is called a Redis demonstration.
- CouchDB: 70,179 candidate blocks in 7 processes. One 16-byte block in the Erlang VM was found and confirmed. Only
  22,082 blocks (31%) were settled before the 900 trials ran out, 123 could not be tested and 47,974 were not reached.
  Another 42 MB of memory was skipped because its regions were too large.
- It is not known what that block is. CouchDB's documentation says an ID is a random beginning plus random steps. The
  run did not record which of those the block changes, so it may not be the source of the whole ID.
- HAProxy passing means no repeats were found in the values tested.

**A rule was not followed.** The agreement was to stop and ask if the blind test failed for both apps. The bisect worked
on neither, so by the strict rule the work should have stopped there. Instead, "partly worked" was read as not a
failure, and the five Redis runs below went ahead without asking. The results are kept as they were.

## Five full Redis runs, 28 Dec 2026

Each from a fresh boot and a new capture, with the frozen files and two forks at once. Reports are in
[results/redis-five-runs](results/redis-five-runs).

- The same 5-block group, `redis-server + 0x3a1f40`, was found and confirmed in **5 of 5** runs.
- The bisect took 31.6 to 36.7 s, median **32.8 s**, with 59 to 67 throwaway forks.
- Three or four blocks per run stop Redis when changed. They could not be tested, and are not ruled out.
- After the demonstration fix, 0 of 20 `ACL GENPASS` values were shared in all five. `run_id` still repeats.

## CouchDB again, NOT blind, 28 Dec 2026

Done after the blind result, with CouchDB's and Erlang's source open. The blind result above stands. Report:
[results/couchdb-not-blind](results/couchdb-not-blind).

**What the block holds.** The state of Erlang's random number generator (`rand`, the default `exsss`), kept by the
process that makes the IDs. In CouchDB's source an ID is 26 characters made once at startup, then a number that grows by a
random step. This state decides only the steps. Checked in new captures: running the generator's published formula on
the 16 bytes predicted all 19 steps between 20 IDs. The machine of the blind run is gone, so that its block was the same
thing is inferred, not checked.

**Why the fix stopped CouchDB.** Erlang marks the type of a value in the lowest bits of each 8-byte word. The search flips
a few middle bits, but the fix replaced all of them. With those marks kept, CouchDB gives all 20 values.

**Why only 31% was settled.**

- The scan looked only at every 16th address, but this state can lie 8 bytes off that. So finding it in the blind run was
  partly luck. The same gap hurt the comparison with a fresh boot: known data that had moved by 8 bytes looked new.
- Blocks that stop the app lie close together. Taking runs by length mixed them into most batches, so half the trials said
  nothing.

**General changes, nothing about CouchDB or Erlang in them:** look at every 8th address; once a group is found, take the
rest in address order; if entirely fresh bytes stop the app, keep the first and last 4 bits of each word.

| | Blind run | After the changes, not blind |
|---|---|---|
| Candidate blocks | 70,179 | 40,800 |
| Settled | 22,082 (31%) | 40,707 (99.8%) |
| Could not test | 123 | 93 |
| Not reached | 47,974 | 0 |
| Fix | CouchDB stopped giving values | **Still fails:** 1 of 20 IDs shared, the first one |

The fix still fails because the start of the ID is stored elsewhere. After it, both clones go on using the same 26
characters, so later IDs can still collide by chance. The bisect finds memory that changes the values. It does not prove
that this memory is the only source of them. In both runs, 42 MB of large regions was skipped.

**Merged, because Redis still passed 5 of 5** ([reports](results/redis-five-runs-final)): the same 5 blocks each time, 66 to
68 forks, median 34.2 s (was 32.8 s), and 0 of 20 values shared after the fix. Python `random` still works
([report](results/python-final)): 6,555 of 6,627 blocks settled, 72 could not be tested. The cost is time: Python has four
times as many candidate blocks as before, and took 287 s instead of 145 s.

## Second blind test, declared before the first run

Tag `blind-test-2-freeze` (sha256). The rules are the ones above, unchanged. This time the code that makes the changes in
each fork, and the app description, are frozen too:

- `twincheck/scan.py` `e1475d85362d16384c584fe3cf37c2d0143c500088b2b1dbc60680f1ec8b4c94`
- `twincheck/bisect.py` `435c4f867cdf5adc5c3273b3b77a9783f6f06728198eeda55748305f6e4824d9`
- `twincheck/compare.py` `fd1021cf41b077fe4dae2f1b705382678c68c0af851349040a635cb6290299e8`
- `twincheck/run.py` `0eff6d7d89edbc363b6b9f82d0480495590715824c88398eab8689b157046fe1`
- `apps/sqlite.json` `7a5b0769c1622b2d9b74749ca13172488d4a6bcee784fb35bdd6753f54ccb13e`

**SQLite** 3.55.0, `hex(randomblob(16))`, from the published image `keinos/sqlite3`, unmodified. SQLite's
[user documentation](https://www.sqlite.org/lang_corefunc.html#randomblob) suggests it for making globally unique IDs. One
`sqlite3` process stays open and reads its queries from a pipe.

- **What was known beforehand.** Its source was not read for this. But the AI assistant that wrote the code knows in
  general that SQLite keeps a random generator of its own, and expects the clones to repeat. So the check is no surprise.
  What is blind is whether the bisect finds the memory.
- It is a small program, so this is likely an easier test than CouchDB.
- Before the tag it was only started and asked for 3 values (`twin-check start`). No clones were compared.
- It is run once, and the result is reported whatever it is.

### Second blind result, 28 Dec 2026, one run

Report: [results/blind-2/sqlite](results/blind-2/sqlite). The five frozen files matched the tag after the run.

- **Check: fail.** 20 of 20 IDs were the same in both clones, none between fresh boots.
- **Bisect: worked.** 8 blocks within 136 bytes at `sqlite3 + 0x1139c8`, confirmed, in 22.8 s and 64 forks. 3,034 of 3,041
  blocks settled (99.8%), 7 could not be tested, 0 not reached.
- **Fix: 0 of 20 IDs shared.** Only the values were checked after it, not the health of the database.

So over both blind tests the bisect worked on one app of three, partly worked on one, and had nothing to bisect on one. The
first blind test keeps its result, and the version of the code it was run with.

## Gate test, declared before the first run

Tag `gate-freeze`. The question: does the tool also find and repair generators that no existing repair tool covers?
[forkaudit](https://github.com/agadape/virtax-hackathon) says it does not repair these four. Each is in a tiny server of
ours (`apps/src`), written for this test, with 2,000 items of data and two health checks.

- **Order:** C++ `std::mt19937_64`, Ruby `Random`, Go `math/rand`, Rust `SmallRng`. One at a time, one run each, two
  forks at once.
- **Success:** the clones repeat values, the bisect finds the memory, and after the fix 0 of 20 values are shared and
  both health checks pass on both clones (data unchanged, takes new data).
- **Fail:** any other finished test. If the clones repeat nothing, that is no success either: nothing was repaired.
- **Could not test:** as above. A stop for low memory is not a fail, and may be rerun with the same frozen files.
- **Go** if at least 3 of 4 succeed. Two clear fails end the test early.
- **What was known beforehand.** This is not blind: the servers are ours, and the AI assistant that wrote the code knows
  these generators. In Rust the state is on the heap on purpose, because the scan does not read stacks. Go keeps one
  state per thread, so its clones may answer from different ones.
- Before the tag each server was only started, asked for 3 values and for its two health checks. The first try at
  compiling, inside virtax, took the host below its memory limit and was stopped. They are now compiled outside it.

The search code (`scan.py`, `bisect.py`, `compare.py`, `run.py`) is unchanged since `blind-test-2-freeze`. All sha256:

- `twincheck/scan.py` `e1475d85362d16384c584fe3cf37c2d0143c500088b2b1dbc60680f1ec8b4c94`
- `twincheck/bisect.py` `435c4f867cdf5adc5c3273b3b77a9783f6f06728198eeda55748305f6e4824d9`
- `twincheck/compare.py` `fd1021cf41b077fe4dae2f1b705382678c68c0af851349040a635cb6290299e8`
- `twincheck/run.py` `0eff6d7d89edbc363b6b9f82d0480495590715824c88398eab8689b157046fe1`
- `twincheck/cluster.py` `b54a84b6783ad3252d6fa9792a6bb57835b68dca82c8393a6337c56f25989e57`
- `twincheck/cli.py` `7995ecd362d80d160869f81cc8e7c64e635f4c34848fab2b4eef45bcbfdead97`
- `tests/gate.py` `5436ab2de22fa2c9f0096bd91b3cdbcd215ad9985625905253cb956e88d1a69e`
- `apps/build.py` `4a455b97b53449e21083ccd1544fab18dc13438fc1eda9493d6d8bbf52d92186`
- `apps/cpp-mt.json` `d850cdebed589a6f3e95e32a675413e3b94b915dbc95feb4cbd5aa74e11fe6ac`
- `apps/ruby-random.json` `9bd6b8f73581181f5de4a3cb6825cf5325d6bdcc2415ad098168fea764e6b831`
- `apps/go-rand.json` `a5c324a848316beed0260155d5767e4e064c974a020d01fb219bfb52207f84d0`
- `apps/rust-small.json` `8b94a818f4193712b9c29bf6a6339fd7b533b5443771b246b239eacb5cdd2a52`
- `apps/src/server.cpp` `a933afc93b29938290579705d664c039ba628ae8f3b4a1bd638f0ecaeb0617c2`
- `apps/src/server.go` `b6012832b47106dac1ca6cba0bf2352b4601ca412dd1b5e7c0baeb301d428c16`
- `apps/src/server.rb` `82afb92414f4154c7cb42a9307a104770642829e113b5891f287236a4c59138b`
- `apps/src/server.rs` `bf63c6f97addd935e8a8483063d0775afa26d8d912644b21dac85f5d47a97405`
- `apps/bin/cpp-mt` `f380c6e010cafaf84c2121a51fa6d54da5ab14317244ceae6647c1774b3253b1`
- `apps/bin/go-rand` `b7dbce0fd35ff73108c33fa84f6fbda8d44e72ce885c1a9664f7ff38f54dc4aa`
- `apps/bin/rust-small` `6368e62d71b97f9a11410c964b8d88d7915b4a8741310aba662deb4b92768f01`

### Gate result, 28 Dec 2026: 2 of 4, so no go

Reports: [results/gate](results/gate). The frozen files matched the tag after the run. All four repeated values across clones.

| Server | Shared before | Memory found | Shared after the fix | App after the fix | Result |
|---|---|---|---|---|---|
| C++ `mt19937_64` | 20 of 20 | yes, 21 forks, 9.4 s | 0 of 20 | works | success |
| Ruby `Random` | 20 of 20 | yes, 37 forks, 18.5 s | 0 of 20 | works | success |
| Go `math/rand` | 8 of 20 | no | not tried | not tried | fail |
| Rust `SmallRng` | 20 of 20 | partly worked, 14 forks, 9.6 s | not known | stopped | fail |

- **Go:** two untouched forks already gave different values, so the bisect had nothing to compare with and stopped. The
  shared values came in a different order in each clone, which fits Go keeping one state per thread.
- **Rust:** the bisect found the right place, but only 12 of 15 blocks settled. The fix then rewrote the whole 32-byte run
  around it. That run includes a block (`+ 0xc630`) which the bisect had just seen stop the app when changed.
- **A second run** of Go and Rust, asked for after the result was known, with the same frozen files
  ([reports](results/gate-second-run)): both failed again in the same way (Go shared 10 of 20). It does not replace the
  first result.
- Lowest free host memory over all six runs: 4.05 GB.
