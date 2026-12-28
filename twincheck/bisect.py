"""Finds the memory behind a repeated value by experiment: change some blocks in a throwaway fork, and see
whether the app still gives the same values. No virtax here: `trial` does the work and is passed in.

trial(blocks) -> "same" | "diverged" | "broke"

Blocks are tuples that start with (pid, address). They come as runs: lists of neighbouring blocks, the likeliest first.
Batches of runs are tried together, and split only when something happens:
  same      none of them matters, and all of them are checked off
  diverged  split until one run is left, then both of its ends are trimmed: that is a group
  broke     split until the block that stops the app is alone, and leave that one out
So the same trials that find the group also check that everything outside it does not matter.
"""


class NotFound(Exception):
    pass


class Search:
    def __init__(self, trial, runs, most_trials=160, most_once_found=90):
        self.run, self.runs, self.most, self.enough = trial, [list(r) for r in runs], most_trials, most_once_found
        self.trials, self.checked, self.left_out, self.groups = 0, 0, [], []

    @property
    def total(self):
        return sum(len(r) for r in self.runs)

    def once(self, blocks):
        self.trials += 1
        return self.run(sorted(blocks, key=lambda b: b[:2]))

    def trim(self, run):
        """run changes the values. Cut both ends back to the first and the last block that matter."""
        def first(blocks):  # the shortest start that changes the values ends with the first block that matters
            lo, hi = 0, len(blocks)
            while hi - lo > 1:
                mid = (lo + hi) // 2
                lo, hi = (mid, hi) if self.once(blocks[:mid]) == "same" else (lo, mid)
            return hi - 1
        run = run[first(run):]
        return run[:len(run) - first(run[::-1])]

    def solve(self, runs):
        """False once out of trials."""
        if not runs:
            return True
        if self.trials >= (self.enough if self.groups else self.most):
            return False
        flat = [b for r in runs for b in r]
        got = self.once(flat)
        if got == "same":
            self.checked += len(flat)
            return True
        if len(runs) > 1:
            half = len(runs) // 2
            parts = runs[:half], runs[half:]
        elif got == "diverged":
            group = self.trim(flat)
            self.groups.append(group)
            self.checked += len(flat)
            return True
        elif len(flat) == 1:
            self.left_out += flat
            return True
        else:
            half = len(flat) // 2
            parts = [flat[:half]], [flat[half:]]
        return all([self.solve(p) for p in parts])

    def find(self):
        if any(self.once([]) != "same" for _ in range(2)):
            raise NotFound("two untouched forks gave different values, so there is nothing to compare with")
        i, size = 0, 1
        while i < len(self.runs) and self.solve(self.runs[i:i + size]):
            i, size = i + size, size * 2
        if not self.groups:
            raise NotFound("no change to the candidate blocks changed the values" if self.checked + len(self.left_out) >= self.total
                           else "gave up: too many trials")
        inside = {b for g in self.groups for b in g}
        if self.once(inside) != "diverged":
            raise NotFound("not confirmed: changing the group alone did not give new values")
        return self.groups
