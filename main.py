# Exact minimum set cover solver: branch and bound with packing lower bound.
import sys
sys.setrecursionlimit(10000)

def solve_one(U, sets):
    full = (1 << U) - 1
    if full == 0:
        return 0
    # dedupe, drop empty, drop dominated (subset of another)
    uniq = list({s for s in sets if s})
    union = 0
    for s in uniq:
        union |= s
    if union != full:
        return -1
    uniq.sort(key=lambda s: -s.bit_count())
    kept = []
    for s in uniq:
        if any(s | k == k for k in kept):
            continue
        kept.append(s)
    sets = kept
    # greedy upper bound
    uncovered, greedy = full, 0
    while uncovered:
        best = max(sets, key=lambda s: (s & uncovered).bit_count())
        uncovered &= ~best
        greedy += 1
    best_ans = [greedy]
    # sets covering each element
    coverers = [[] for _ in range(U)]
    for s in sets:
        m = s
        while m:
            b = m & -m
            coverers[b.bit_length() - 1].append(s)
            m ^= b
    max_size = max(s.bit_count() for s in sets)

    def lower_bound(uncovered):
        # packing: greedily pick elements no single set covers two of
        lb, rest = 0, uncovered
        while rest:
            b = rest & -rest
            e = b.bit_length() - 1
            lb += 1
            blocked = 0
            for s in coverers[e]:
                blocked |= s
            rest &= ~blocked
        cnt = uncovered.bit_count()
        return max(lb, -(-cnt // max_size))

    def search(uncovered, chosen):
        if not uncovered:
            if chosen < best_ans[0]:
                best_ans[0] = chosen
            return
        if chosen + lower_bound(uncovered) >= best_ans[0]:
            return
        # branch on uncovered element with fewest coverers
        rest, pick, pick_list = uncovered, -1, None
        while rest:
            b = rest & -rest
            e = b.bit_length() - 1
            lst = coverers[e]
            if pick_list is None or len(lst) < len(pick_list):
                pick, pick_list = e, lst
                if len(lst) <= 2:
                    break
            rest ^= b
        # try coverers covering most first
        ordered = sorted(pick_list, key=lambda s: -(s & uncovered).bit_count())
        for s in ordered:
            search(uncovered & ~s, chosen + 1)

    search(full, 0)
    return best_ans[0]

def main():
    data = list(map(int, sys.stdin.buffer.read().split()))
    if not data:
        return
    it = iter(data)
    t = next(it)
    out = []
    for _ in range(t):
        U = next(it); M = next(it)
        sets = []
        for _ in range(M):
            k = next(it)
            mask = 0
            for _ in range(k):
                mask |= 1 << next(it)
            sets.append(mask)
        out.append(str(solve_one(U, sets)))
    sys.stdout.write('\n'.join(out) + '\n')

if __name__ == '__main__':
    main()
