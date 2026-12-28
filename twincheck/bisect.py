"""Finds the memory behind a repeated value by experiment: change some blocks in a throwaway fork, and see
whether the app still gives the same values. No virtax here: `trial` does the work and is passed in.

trial(blocks) -> "same" | "diverged" | "broke"

Blocks are tuples that start with (pid, address). They come as runs: lists of neighbouring blocks, the likeliest first.
Batches of runs are tried together, and split only when something happens:
  same      none of them matters, and all of them are settled
  diverged  split until one run is left, then both of its ends are trimmed: that is a group
  broke     split until the block that stops the app is alone: that one could not be tested
So the same trials that find the group also check that everything outside it does not matter.
Batches grow while nothing happens and shrink when the app stops, because where many blocks stop the app a large
batch almost always holds one of them and says nothing. Once a group is found, or half the trials are used, the other
runs are taken in address order: blocks that stop the app sit close together, so the memory between goes quickly. A few batches are tried at once, each in its own fork.
"""
from collections import deque
from concurrent.futures import ThreadPoolExecutor


class NotFound(Exception):
    pass


class Search:
    def __init__(self, trial, runs, most_trials=900, at_once=2):
        self.run, self.runs, self.most, self.at_once = trial, [list(r) for r in runs], most_trials, at_once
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

    def split(self, runs):
        if len(runs) > 1:
            return [runs[:len(runs) // 2], runs[len(runs) // 2:]]
        return [[runs[0][:len(runs[0]) // 2]], [runs[0][len(runs[0]) // 2:]]]

    def settle(self):
        """Goes through every run, in order, until all are settled or the trials run out."""
        todo, at, size, rest, near = deque(), 0, 1, self.runs, False
        with ThreadPoolExecutor(self.at_once) as pool:
            while self.trials < self.most:
                if not near and (self.groups or self.trials > self.most / 2):
                    rest, at, near = sorted(rest[at:], key=lambda r: r[0][:2]), 0, True
                batch = []
                while len(batch) < self.at_once and (todo or at < len(rest)):
                    if todo:
                        batch.append(todo.popleft())
                    else:
                        batch.append(rest[at:at + size])
                        at += size
                if not batch:
                    return
                for runs, got in zip(batch, list(pool.map(lambda b: self.once([x for r in b for x in r]), batch))):
                    n = sum(map(len, runs))
                    if got == "same":
                        self.checked += n
                        size = min(size * 2, 4096) if len(runs) >= size else size
                    elif got == "diverged" and len(runs) == 1:
                        self.groups.append(self.trim(runs[0]))
                        self.checked += n
                    elif n == 1:
                        self.left_out += runs[0]
                    else:
                        todo.extendleft(reversed(self.split(runs)))
                        size = max(1, len(runs) // 2) if got == "broke" else size

    def find(self):
        if any(self.once([]) != "same" for _ in range(2)):
            raise NotFound("two untouched forks gave different values, so there is nothing to compare with")
        self.settle()
        if not self.groups:
            raise NotFound("no change to the candidate blocks changed the values" if self.checked + len(self.left_out) >= self.total
                           else "gave up: too many trials")
        inside = {b for g in self.groups for b in g}
        if self.once(inside) != "diverged":
            raise NotFound("not confirmed: changing the group alone did not give new values")
        return self.groups
