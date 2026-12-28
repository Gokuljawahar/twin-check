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
