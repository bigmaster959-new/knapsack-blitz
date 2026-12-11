#!/usr/bin/env python3
"""0/1 knapsack blitz solver: fastest exact solver, Python 3.13 stdlib only.

Reads the batch from /input/<id>.in, writes one answer per case to
/output/<id>.out. Standard input is closed and standard output is not read.
Under the process driver the mounts are host directories named by
MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR instead, so those are read first
with /input and /output as the fallback.

Per case the solver picks the cheapest exact method the case's bounds allow:
  * every usable item fits  -> sum of values
  * n * W <= 2,000,000     -> DP over capacities
  * n * total value <= 2M   -> DP over values
  * n <= 30                 -> meet in the middle
  * otherwise               -> Pareto-frontier DP (fallback; the rules
                               guarantee one of the four bounds holds)

Speed notes: input is parsed with one map(int, bytes.split()); the dense
DPs run their inner loop as a list comprehension over zipped slices (C-level
iteration, no per-element Python loop); when items far outnumber the
capacity, each weight keeps only its top floor(W / w) values (an optimum
takes at most that many of one weight, and the highest-valued ones).
No item is ever pruned by weight/value dominance
(that is unsound for 0/1 knapsack: a dominated item can still belong to
the optimum together with its dominator); only overweight and zero-value
items are dropped, which never changes the optimum.
"""

import os
from bisect import bisect_right

WEIGHT_DP_LIMIT = 2_000_000
VALUE_DP_LIMIT = 2_000_000


def dp_weight(items, W):
    """Dense DP over capacities. dp[w] = best value with weight exactly <= w.
    items: list of (weight, value), all weights <= W, values > 0."""
    dp = [0] * (W + 1)
    for wt, val in items:
        # dp[w] = max(dp[w], dp[w - wt] + val) for w in wt..W.
        # zip(dp[wt:], dp) pairs dp[w] with dp[w - wt]; the RHS is fully
        # evaluated (slice copy + live list, unmutated during the comp)
        # before the slice assignment writes it back.
        dp[wt:] = [a if a >= b + val else b + val
                   for a, b in zip(dp[wt:], dp)]
    return dp[W]


def dp_value(items, W, total_v):
    """Dense DP over values. dp[v] = min weight achieving value v.
    items: list of (weight, value), values > 0."""
    INF = 1 << 62
    dp = [INF] * (total_v + 1)
    dp[0] = 0
    for wt, val in items:
        dp[val:] = [a if a <= b + wt else b + wt
                    for a, b in zip(dp[val:], dp)]
    for v in range(total_v, -1, -1):
        if dp[v] <= W:
            return v
    return 0


def meet_in_middle(items, W):
    """n <= 30: enumerate both halves, prune dominated pairs, bisect."""
    half = len(items) // 2
    left = items[:half]
    right = items[half:]

    def gen(part):
        sums = [(0, 0)]
        for wt, val in part:
            sums += [(w + wt, v + val) for w, v in sums]
        return sums

    right_sums = sorted((w, v) for w, v in gen(right) if w <= W)
    rw = []
    rv = []
    best = -1
    for w, v in right_sums:
        if v > best:
            best = v
            rw.append(w)
            rv.append(v)
    ans = 0
    for w, v in gen(left):
        if w > W:
            continue
        i = bisect_right(rw, W - w) - 1
        if i >= 0:
            tot = v + rv[i]
            if tot > ans:
                ans = tot
    return ans


def pareto(items, W):
    """Fallback: keep the non-dominated (weight, value) frontier.
    Correct for any case; used only if no bound applies (should not happen)."""
    frontier = [(0, 0)]
    for wt, val in items:
        cand = [(w + wt, v + val) for w, v in frontier if w + wt <= W]
        merged = sorted(frontier + cand)
        pruned = []
        best = -1
        for w, v in merged:
            if v > best:
                best = v
                pruned.append((w, v))
        frontier = pruned
    return frontier[-1][1] if frontier else 0


def topk_reduce(items, W):
    """Per distinct weight keep only the top floor(W / w) values.

    Sound: a solution takes at most floor(W / w) items of weight w, and
    among equal-weight items it always takes the highest values. Only
    useful when n >> W (many items share weights); skipped otherwise.
    """
    by_w = {}
    for w, v in items:
        by_w.setdefault(w, []).append(v)
    out = []
    for w, vs in by_w.items():
        k = W // w
        if k <= 0:
            continue
        vs.sort(reverse=True)
        out.extend((w, v) for v in vs[:k])
    return out


def solve_case(items, W):
    """items: list of (weight, value) as read. Returns the optimum value."""
    # Drop overweight and zero-value items (never part of an optimum).
    usable = [(w, v) for w, v in items if w <= W and v > 0]
    if not usable:
        return 0
    total_w = 0
    total_v = 0
    for w, v in usable:
        total_w += w
        total_v += v
    if total_w <= W:
        return total_v
    n = len(usable)
    # When items far outnumber the capacity, most share a weight; keep
    # only the ones an optimum could ever take (see topk_reduce).
    if n > W:
        usable = topk_reduce(usable, W)
        n = len(usable)
        total_v = 0
        for _, v in usable:
            total_v += v
    cost_w = n * W
    cost_v = n * total_v
    if cost_w <= WEIGHT_DP_LIMIT and cost_w <= cost_v:
        return dp_weight(usable, W)
    if cost_v <= VALUE_DP_LIMIT:
        return dp_value(usable, W, total_v)
    if n <= 30:
        return meet_in_middle(usable, W)
    return pareto(usable, W)


def main():
    # Under the Docker driver (and on the server) the mounts are at /input
    # and /output; under the process driver they are host directories named
    # by MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR. Read the env first so the
    # same program works in both; fall back to the mount paths.
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    names = os.listdir(in_dir)
    name = names[0]
    with open(os.path.join(in_dir, name), "rb") as f:
        data = f.read().split()
    nums = map(int, data)
    t = next(nums)
    out_lines = []
    for _ in range(t):
        n = next(nums)
        W = next(nums)
        items = [(next(nums), next(nums)) for _ in range(n)]
        out_lines.append(str(solve_case(items, W)))
    os.makedirs(out_dir, exist_ok=True)
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(out_dir, out_name), "w") as f:
        f.write("\n".join(out_lines))
        f.write("\n")


if __name__ == "__main__":
    main()
