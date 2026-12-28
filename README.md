# Twin Check

**Finds and repairs repeated randomness by experiment, without knowing the generator.**

Copy a running machine and both copies may hand out the same "random" password. Twin Check finds values that repeat
across clones of a [virtax](https://github.com/boxd-sh/virtax) point. Then it finds the memory behind them **by
experiment**: it changes parts of the app's memory in throwaway forks until the values change.

It was built for the virtax holiday hackathon. It is a demonstration, not a proven general tool: it does not work on every
app, and the failures are listed here too.

## Four generators: it repaired 2 of 4

The last test, on 28 Dec 2026, used four tiny servers of ours, each with a random generator that
[forkaudit](https://github.com/agadape/virtax-hackathon) says it does not repair. The rules were fixed before the first
run: at least 3 of 4 had to succeed. **Only 2 did, so the test failed.**

| Generator | Values shared by two clones | Memory found? | Shared after the repair | App still works? |
|---|---|---|---|---|
| **C++** `std::mt19937_64` | 20 of 20 | **Yes**, in 9.4 s | **0 of 20** | Yes |
| **Ruby** `Random` | 20 of 20 | **Yes**, in 18.5 s | **0 of 20** | Yes |
| **Go** `math/rand` | 8 of 20 | **No** | Not tried | Not tried |
| **Rust** `SmallRng` | 20 of 20 | Partly: found, but 3 of 15 blocks could not be tested | Not known | **No**, the repair stopped it |

- **Go, likely cause (not proven):** Go keeps a separate random state for each thread, and a clone may answer from any of
  them. What is certain: two untouched clones gave different values, so the search had nothing to compare with.
- **Rust, likely cause (not proven):** the repair rewrites the whole stretch of memory around what it found. Here that
  included a block that had stopped the app when the search changed it.

A second run of Go and Rust with the same code failed in the same way. These servers are ours, so this was not a blind
test. See the [rules and record](NOTES.md#gate-test-declared-before-the-first-run) and the [reports](results/gate).

To see the C++ repair from start to finish, run `./demo-cpp.sh` ([what it needs](#run-it)).

## Results on real apps

Across two blind tests, the search fully worked on one app of three. All from 28 Dec 2026, on virtax 0.1.25. The bisect is the search for the memory.

| App | Do clones repeat values? | Did the bisect find the memory? | After the demonstration fix |
|---|---|---|---|
| **Redis 7.2.5** `ACL GENPASS`, 5 full runs | **Yes**, 20 of 20 passwords, in all 5 runs | **Worked in 5 of 5 runs**, median 34.2 s | 0 of 20 shared, in all 5 runs |
| **HAProxy 3.2** `uuid()`, blind test 1 | No repeats found in the values tested | Nothing to bisect | Not tried |
| **CouchDB 3.5.4** `/_uuids`, blind test 1 | **Yes**, 20 of 20 IDs | **Partly worked:** one block confirmed, 31% of blocks settled | **Failed:** CouchDB stopped giving values |
| **SQLite 3.55.0** `randomblob(16)`, blind test 2 | **Yes**, 20 of 20 IDs | **Worked**, in 22.8 s | 0 of 20 shared |

*Blind* means the app was named, and the code that searches and judges was frozen and pushed, before its clones were
compared. After test 1 the search was improved, using CouchDB with its source open. Then it was frozen again for test 2. On
CouchDB, **not blind**, the improved search settles 99.8% of blocks, but the fix **still fails**: 1 of 20 IDs is shared.

Rules and full record: [NOTES.md](NOTES.md). Raw reports: [Redis](results/redis-five-runs-final),
[blind test 1](results/blind), [blind test 2](results/blind-2), [CouchDB again](results/couchdb-not-blind),
[sample report](results/sample/report.md). Tags: `blind-test-freeze`, `blind-test-2-freeze`, `gate-freeze`.

## Limits

- **`run_id` still repeats after the fix.** Redis makes it at startup, before the capture. The fix changes what Redis
  generates next, not what it has already generated.
- **The fix is a demonstration, not a production patch.** It writes fresh bytes into a paused process. If you can, start
  the app after cloning, or make the app reseed itself.
- **The memory found may not be the only source.** In CouchDB it decides only the last part of each ID. The start is
  stored elsewhere, and stays the same in every clone.
- **A pass means "no repeats found in the values tested".** It never means "safe".
- **Some memory cannot be tested.** In each Redis run, 3 to 5 of about 680 blocks stopped Redis when changed. They are
  listed as "could not test", not ruled out. Memory regions that are too large are skipped, and the report says how much.
- **Known miss:** a token that mixes repeated random state with the time looks different in every clone, so it passes.
- **This is not a claim of a vulnerability.** These apps are unsafe *when a running machine is cloned*, which they do not
  promise to support.

## Run it

You need:

- a [virtax cluster](https://docs.virtax.dev/setup/install); one server is enough. This was tested on one x86-64 machine
  only.
- `vx`, signed in, on a Linux machine with Python 3.10 or later. There is nothing else to install.
- about 3 GB of free memory, and internet access the first time, to fetch the app images.

```sh
git clone https://github.com/Gokuljawahar/twin-check.git
cd twin-check
./twin-check demo
```

If `vx` is not on your `PATH`, set `VX` to its full path. If you use an API key instead of `vx login`, set `VIRTAX_API`
and `VIRTAX_API_KEY`.

The demo takes 2 to 3 minutes once the images are there. It checks an app that should pass (Python `secrets`) and one
that should fail (Python `random`). Then it checks Redis, finds the memory, applies the fix and checks again. Last, it
checks Node's `crypto.randomUUID()`, detection only. It ends with `demo: every step went as expected`, and writes a
report like [this one](results/sample/report.md) to `runs/`.

**The C++ repair alone** takes about a minute, and also needs `g++`:

```sh
./demo-cpp.sh
```

It compiles the server, compares two clones, finds the memory, repairs it and compares again. It ends with
`C++ repair: success`.

```sh
./twin-check check redis --fix         # one app; leave out --fix to only compare
./twin-check repeat redis --runs 5     # the whole check, each time from a fresh boot and capture
./twin-check clean                     # remove what a killed run left behind
python3 -m unittest discover -s tests -t .
```

Exit codes: **0** pass, **1** fail, **2** could not test. `check redis --fix` exits 1 even when the fix works, because
the machine you would clone still fails. `demo` exits 0 when every step went as expected.

It stops with "could not test" if the host has less than 1.05 GB of free memory (`--min-free`). To check another app, copy
a file in [apps](apps): it needs an image, a start command, and a command that prints new values.
The four servers are built with `python3 apps/build.py cpp-mt` (or `go-rand`, `rust-small`); Ruby needs no build.

## How it works

1. **Capture.** Boot the app, let it settle, capture a point. Capture again with the app's processes paused, so every
   fork wakes in exactly the same state.
2. **Compare.** Ask 2 clones and 2 fresh boots for 20 values each, one at a time. It is a fail only if clones share
   values that differ on one machine and across fresh boots. Constants and short values never count.
3. **Scan.** Read the writable memory of every process of the app. Keep 16-byte blocks, at every 8th byte, that look random and are not in a
   fresh boot, and small counters that rose while the app made values.
4. **Bisect.** Each trial is a new fork: change some blocks, wake the app, compare its values with an untouched fork.
   *Same* rules all those blocks out. *Different* narrows the search. If the app *stops*, the batch is split until the
   blocks that stop it stand alone.
5. **Confirm.** Change only the blocks found. The values must change.
6. **Fix and check again.** Write fresh bytes there in each clone before the app wakes, and compare once more. If entirely
   fresh bytes stop the app, keep the first and last 4 bits of each word, where language runtimes mark types.

In all 5 Redis runs it found the same 5 blocks, at `redis-server + 0x3a1f40`. That fits Redis's source, where
[`getRandomBytes`](https://github.com/redis/redis/blob/7.2.5/src/util.c#L855) reads a 64-byte seed from `/dev/urandom`
once, then only counts up. Both the seed and the counter are copied into every clone.

virtax makes this practical: a trial is a whole running machine, forked from a point and thrown away. Each Redis bisect
used 66 to 68 of them.

## What is new, and what is not

**Not new:** the problem, comparing clones and fresh machines to find it, and repairing it.

- The kernel's own generator is already handled. Linux reseeds it when a machine is cloned, through
  [VMGENID](https://github.com/torvalds/linux/blob/master/drivers/virt/vmgenid.c). That does not reach random state kept
  inside an app.
- Firecracker's docs [say so](https://github.com/firecracker-microvm/firecracker/blob/main/docs/snapshotting/random-for-clones.md):
  some applications keep their own entropy pools, and there is no generic solution.
- [Restoring Uniqueness in MicroVM Snapshots](https://arxiv.org/abs/2102.12892) (2021) studies the problem and proposes
  two new interfaces for it.
- [PandaStack](https://www.pandastack.ai/blog/snapshot-clone-randomness-problem-explained/) describes forking a snapshot
  many times and checking that every value is different.
- AWS has a [scanner](https://github.com/aws/aws-lambda-snapstart-java-rules) for Java code that may break when restored
  from a snapshot.
- Node's behaviour was already known: `randomUUID()`
  [caches random data](https://nodejs.org/api/crypto.html#cryptorandomuuidoptions) for up to 128 UUIDs, and
  [google/adk-js#1144](https://github.com/google/adk-js/issues/1144) reports repeats across restored machines.

**Two other entries in this hackathon solve the same problem, and published before this one:**

- **[forkaudit](https://github.com/agadape/virtax-hackathon)** finds and repairs known generators in running programs, as a
  virtax guest service. Every clone is repaired before the app runs. It covers far more than this does: OpenSSL, Node,
  Python, Java, Rust's `rand`, Redis, PostgreSQL, SQLite and others, tested on 21 programs. If your app is on its list, use
  it. By its own README (28 Dec 2026) it does not repair Go's `math/rand`, C++'s `<random>`, Rust's `SmallRng`, Ruby, PHP or
  Bun.
- **[Selfsame](https://github.com/Paulos-ui/selfsame)** finds values that a clone repeats, compares them with a separate
  machine, and repairs by restarting or reloading the program.

Both had already shown that Redis's `ACL GENPASS` repeats across clones, and forkaudit already repairs it, and SQLite's
`randomblob()`, without a restart. An earlier version of this README missed both projects and claimed too much.

**What is different here:** how the memory is found. forkaudit recognises each generator by facts about it that its author
wrote down. Twin Check knows no generators. It finds the memory by experiment, changing blocks in throwaway forks until the
values change. I found no other tool that does that, but the search was not exhaustive. The price is time: about half a
minute for Redis, and up to 10 minutes for CouchDB.

Everything in this repository was made during the hackathon, with the help of an AI assistant (Claude).

## License

[MIT](LICENSE)
