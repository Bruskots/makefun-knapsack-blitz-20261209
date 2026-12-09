"""0/1 Knapsack Blitz -- adaptive exact solver.

Reads every ``*.in`` batch in MAKEFUN_INPUT_DIR (default ``/input``) and
writes one ``<id>.out`` per batch into MAKEFUN_OUTPUT_DIR (default
``/output``).  Each batch holds T cases; each case is N, W followed by N
``weight value`` pairs.  Every answer is the exact maximum total value.

Per case the solver picks the cheapest exact method the bounds allow:

* everything usable fits            -> sum of values (O(n));
* n * W small                        -> DP over capacities;
* n * total-value small              -> DP over values;
* n <= 30                            -> meet in the middle;
* otherwise (unreachable under the stated bounds) -> Pareto frontier.

Items are first filtered to usable ones (weight <= W, value > 0).  No
further item is dropped: in 0/1 knapsack an item that looks dominated
can still belong to the unique optimum together with its dominator
(e.g. (4,40) and (6,30) with W=10: optimum 70 needs both), so any
cross-item dominance prune would be wrong.

Speed notes: one fast C-level integer parse of the whole file, tight
list-comprehension DP steps (one slice assignment per item, no Python
loop over capacities), and local-variable binding in the hot paths.
Standard library only, no network.
"""

import os
from bisect import bisect_right

CAP_LIMIT = 2_000_000
VAL_LIMIT = 2_000_000


def dp_capacity(items, cap):
    """Max value with capacity ``cap``; items are (weight, value)."""
    dp = [0] * (cap + 1)
    for w, v in items:
        # dp[x] = max(dp[x], dp[x - w] + v) for x in [w, cap].
        # The right-hand slices are built before the assignment lands,
        # so the in-place update never reads a value written this round.
        hi = cap + 1 - w
        dp[w:] = [a if a >= (b := x + v) else b
                  for a, x in zip(dp[w:], dp[:hi])]
    return dp[cap]


def dp_value(items, cap, total_value):
    """Max value with capacity ``cap`` via min-weight-per-value DP."""
    big = 1 << 62
    dp = [big] * (total_value + 1)
    dp[0] = 0
    for w, v in items:
        # dp[x] = min(dp[x], dp[x - v] + w) for x in [v, total_value].
        hi = total_value + 1 - v
        dp[v:] = [a if a <= (b := x + w) else b
                  for a, x in zip(dp[v:], dp[:hi])]
    best = 0
    for val, wt in enumerate(dp):
        if wt <= cap:
            best = val
    return best


def _subsets(items, cap):
    """All (weight, value) subset sums within ``cap``."""
    subs = [(0, 0)]
    for w, v in items:
        subs += [(sw + w, sv + v) for sw, sv in subs if sw + w <= cap]
    return subs


def meet_in_middle(items, cap):
    """Exact meet in the middle for n <= 30."""
    half = len(items) // 2
    left = _subsets(items[:half], cap)
    right = _subsets(items[half:], cap)
    right.sort()
    rw = []
    rv = []
    best = -1
    for w, v in right:
        if v > best:
            rw.append(w)
            rv.append(v)
            best = v
    ans = 0
    for w, v in left:
        j = bisect_right(rw, cap - w) - 1
        if j >= 0:
            tot = v + rv[j]
            if tot > ans:
                ans = tot
    return ans


def pareto(items, cap):
    """Exact Pareto-frontier DP (safety net; unreachable per the bounds)."""
    frontier = [(0, 0)]  # (weight, value), weight asc, value strictly up
    for w, v in items:
        merged = sorted(frontier +
                        [(fw + w, fv + v) for fw, fv in frontier
                         if fw + w <= cap],
                        key=lambda p: (p[0], -p[1]))
        pruned = []
        best = -1
        last_w = -1
        for fw, fv in merged:
            if fw == last_w:
                continue  # same weight: first entry holds the best value
            if fv > best:
                pruned.append((fw, fv))
                best = fv
                last_w = fw
        frontier = pruned
    return frontier[-1][1] if frontier else 0


def solve_case(items, cap):
    if cap <= 0 or not items:
        return 0
    usable = [(w, v) for w, v in items if w <= cap and v > 0]
    if not usable:
        return 0
    total_w = 0
    total_v = 0
    for w, v in usable:
        total_w += w
        total_v += v
    if total_w <= cap:
        return total_v
    n = len(usable)
    cap_cost = n * cap
    val_cost = n * total_v
    if cap_cost <= CAP_LIMIT and cap_cost <= val_cost:
        return dp_capacity(usable, cap)
    if val_cost <= VAL_LIMIT:
        return dp_value(usable, cap, total_v)
    if cap_cost <= CAP_LIMIT:
        return dp_capacity(usable, cap)
    if n <= 30:
        return meet_in_middle(usable, cap)
    return pareto(usable, cap)


def solve_all(data):
    """Parse one batch (bytes) and return the list of answers."""
    nums = list(map(int, data.split()))
    if not nums:
        return []
    t = nums[0]
    i = 1
    out = []
    for _ in range(t):
        n = nums[i]
        cap = nums[i + 1]
        i += 2
        items = []
        for _ in range(n):
            items.append((nums[i], nums[i + 1]))
            i += 2
        out.append(solve_case(items, cap))
    return out


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    for name in os.listdir(in_dir):
        if not name.endswith(".in"):
            continue
        with open(os.path.join(in_dir, name), "rb") as f:
            answers = solve_all(f.read())
        with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as f:
            if answers:
                f.write("\n".join(map(str, answers)) + "\n")


if __name__ == "__main__":
    main()
