"""The verdict rule, on lists of values only. No virtax here, so it can be tested anywhere."""
import math
import string

PASS, FAIL, UNTESTED = 0, 1, 2
WORDS = {PASS: "PASS: no repeats found in the values tested", FAIL: "FAIL: clones repeat values",
         UNTESTED: "COULD NOT TEST"}
MIN_BITS = 64


def bits(value):
    """The most bits a value can carry, from its length and the characters it uses."""
    v = value.replace("-", "")
    if v and all(c in string.hexdigits for c in v):
        return len(v) * 4
    if v.isalnum():
        return len(v) * math.log2(62)
    return len(v) * 6


def shared(a, b):
    return len(set(a) & set(b))


def judge(clones, fresh):
    """clones, fresh: lists of values, one list per machine, asked one at a time and in order."""
    lists = clones + fresh
    if len(clones) < 2 or len(fresh) < 2 or any(not l for l in lists):
        return UNTESTED, "a machine gave no values"
    if min(bits(v) for l in lists for v in l) < MIN_BITS:
        return UNTESTED, f"values are shorter than {MIN_BITS} bits, so they can match by chance"
    if any(len(set(l)) < len(l) for l in lists):
        return UNTESTED, "values repeat on one machine, so the app does not mean them to be unique"
    pairs = [(x, y) for i, x in enumerate(fresh) for y in fresh[i + 1:]]
    if any(shared(x, y) for x, y in pairs):
        return UNTESTED, "fresh boots repeat too: the values were fixed before the capture, in the image"
    pairs = [(x, y) for i, x in enumerate(clones) for y in clones[i + 1:]]
    most = max(shared(x, y) for x, y in pairs)
    if most:
        order = "in the same order" if all(x == y for x, y in pairs) else "not all in the same place"
        return FAIL, f"up to {most} of {len(clones[0])} values shared between clones, {order}; none between fresh boots"
    return PASS, f"0 of {len(clones[0])} values shared between clones"
