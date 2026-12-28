"""Finds the memory behind a repeated value by experiment: change some blocks in a throwaway fork, and see
whether the app still gives the same values. No virtax here: `trial` does the work and is passed in.

trial(blocks) -> "same" | "diverged" | "broke"
"""
SPAN = 4096      # blocks closer together than this are reported as one group
NEAR = 16
MOST_GROUPS = 6
MOST_BREAKERS = 15


class NotFound(Exception):
    pass


class Search:
    def __init__(self, trial, blocks, most_trials=220):
        self.run, self.blocks, self.left = trial, list(blocks), most_trials
        self.breakers, self.trials = [], 0

    def once(self, blocks):
        if self.left <= 0:
            raise NotFound("gave up: too many trials")
        self.left -= 1
        self.trials += 1
        return self.run(blocks)

    def diverges(self, blocks):
        """Whether these blocks change the values, after leaving out any that only break the app."""
        blocks = [b for b in blocks if b not in self.breakers]
        while blocks:
            got = self.once(blocks)
            if got != "broke":
                return got == "diverged"
            if len(self.breakers) >= MOST_BREAKERS:
                raise NotFound("gave up: too many blocks break the app when changed")
            lo, hi = 0, len(blocks)  # blocks[:hi] breaks it, blocks[:lo] does not
            while hi - lo > 1:
                mid = (lo + hi) // 2
                lo, hi = (lo, mid) if self.once(blocks[:mid]) == "broke" else (mid, hi)
            self.breakers.append(blocks[hi - 1])
            blocks = blocks[:hi - 1] + blocks[hi:]
        return False

    def first(self, blocks):
        """Index of the first block that matters: the end of the shortest start that diverges."""
        lo, hi = 0, len(blocks)
        while hi - lo > 1:
            mid = (lo + hi) // 2
            lo, hi = (lo, mid) if self.diverges(blocks[:mid]) else (mid, hi)
        return hi - 1

    def last(self, blocks):
        return len(blocks) - 1 - self.first(blocks[::-1])

    def groups(self, blocks, depth=0):
        """blocks is known to diverge. Trim both ends, then split at the widest gap until each group is small."""
        blocks = [b for b in blocks if b not in self.breakers]
        i = self.first(blocks)
        blocks = blocks[i:]
        if len(blocks) > 2 * NEAR and not self.diverges(blocks[NEAR:]):  # usually the group ends close by
            blocks = blocks[:NEAR]
        blocks = blocks[:self.last(blocks) + 1] if len(blocks) > 1 else blocks
        if blocks[0][0] == blocks[-1][0] and blocks[-1][1] - blocks[0][1] <= SPAN:
            return [blocks]
        if depth >= MOST_GROUPS:
            raise NotFound("gave up: the blocks that matter are in too many places")
        gap = max(range(1, len(blocks)), key=lambda k: (blocks[k][0] != blocks[k - 1][0], blocks[k][1] - blocks[k - 1][1]))
        out = []
        for part in (blocks[:gap], blocks[gap:]):
            if self.diverges(part):
                out += self.groups(part, depth + 1)
        return out

    def find(self):
        if any(self.once([]) != "same" for _ in range(2)):
            raise NotFound("two untouched forks gave different values, so there is nothing to compare with")
        if not self.diverges(self.blocks):
            raise NotFound("changing every candidate block left the values the same")
        groups = self.groups(self.blocks)
        inside = {b for g in groups for b in g}
        outside = [b for b in self.blocks if b not in inside and b not in self.breakers]
        if not self.diverges(sorted(inside, key=lambda b: b[:2])):
            raise NotFound("not confirmed: changing the group alone left the values the same")
        if outside and self.diverges(outside):
            raise NotFound("not confirmed: changing everything outside the group changed the values too")
        return groups
