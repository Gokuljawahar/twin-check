# Twin Check

Finds values that repeat across clones of a [virtax](https://virtax.dev) point, and the memory behind them.

**What the fix does not cover:** Redis makes its `run_id` when it starts, before the capture. It is still the same in
every clone after the demonstration fix. The fix changes what Redis generates next, not what it has already generated.

A pass means "no repeats found in the values tested". It never means "safe".

Work in progress for the virtax holiday hackathon. The rules for the results are in [NOTES.md](NOTES.md).
