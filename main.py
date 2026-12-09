import os
import sys


def repunit(lane, lanes):
    r = 1
    block = 1
    while block < lanes:
        r |= r << (lane * block)
        block <<= 1
    return r & ((1 << (lane * lanes)) - 1)


def dp_capacity(items, cap, total_v):
    lane = total_v.bit_length() + 2
    lanes = cap + 1
    rep = repunit(lane, lanes)
    high = rep << (lane - 1)
    full = rep * ((1 << lane) - 1)
    dp = 0
    for w, v in items:
        cand = ((dp + v * rep) << (w * lane)) & full
        m = ((dp | high) - cand) & high
        keep = m - (m >> (lane - 1))
        dp = cand ^ ((dp ^ cand) & keep)
    return (dp >> (cap * lane)) & ((1 << (lane - 1)) - 1)


def dp_value(items, cap, total_v, total_w, max_w):
    inf = total_w + 1
    lane = max(inf + max_w, cap).bit_length() + 2
    lanes = total_v + 1
    rep = repunit(lane, lanes)
    high = rep << (lane - 1)
    full = rep * ((1 << lane) - 1)
    inf_pat = inf * rep
    dp = inf_pat
    dp &= ~((1 << lane) - 1)  # value 0 costs weight 0
    for w, v in items:
        cand = ((dp + w * rep) << (v * lane)) & full
        cand |= inf_pat & ((1 << (v * lane)) - 1)
        m = ((cand | high) - dp) & high  # lanes where cand >= dp
        keep_dp = m - (m >> (lane - 1))
        dp = cand ^ ((dp ^ cand) & keep_dp)
    # Highest value lane whose min weight fits.
    cap_pat = cap * rep
    m = ((cap_pat | high) - dp) & high
    if not m:
        return 0
    return (m.bit_length() - 1) // lane


def frontier(items, cap):
    front = [(0, 0)]
    for wi, vi in items:
        cand = [(w + wi, v + vi) for w, v in front if w + wi <= cap]
        if not cand:
            continue
        merged = []
        i = j = 0
        best = -1
        nf, nc = len(front), len(cand)
        while i < nf or j < nc:
            if j >= nc or (i < nf and front[i][0] < cand[j][0]):
                w, v = front[i]
                i += 1
            elif i >= nf or cand[j][0] < front[i][0]:
                w, v = cand[j]
                j += 1
            else:
                w = front[i][0]
                v = front[i][1] if front[i][1] >= cand[j][1] else cand[j][1]
                i += 1
                j += 1
            if v > best:
                merged.append((w, v))
                best = v
        front = merged
        if len(front) > 80000:
            return None
    return front[-1][1]


def solve_case(weights, values, cap):
    if cap <= 0 or not weights:
        return 0
    if max(weights) <= cap and min(values) > 0:
        total_w = sum(weights)
        total_v = sum(values)
        if total_w <= cap:
            return total_v
        items = list(zip(weights, values))
        max_w = max(weights)
    else:
        items = [(w, v) for w, v in zip(weights, values) if 0 < w <= cap and v > 0]
        if not items:
            return 0
        total_w = 0
        total_v = 0
        max_w = 0
        for w, v in items:
            total_w += w
            total_v += v
            if w > max_w:
                max_w = w
        if total_w <= cap:
            return total_v
    if len(items) > 64:
        # At most cap//w items of any one weight can fit: keep the best.
        by_w = {}
        for w, v in items:
            by_w.setdefault(w, []).append(v)
        kept = []
        for w, vs in by_w.items():
            k = cap // w
            if len(vs) > k:
                vs.sort(reverse=True)
                vs = vs[:k]
            kept.extend((w, v) for v in vs)
        items = kept
        # Bundle identical items (binary splitting) for duplicate-heavy cases.
        counts = {}
        for item in items:
            counts[item] = counts.get(item, 0) + 1
        if len(counts) < len(items):
            bundled = []
            for (w, v), c in counts.items():
                k = 1
                while c:
                    take = k if k < c else c
                    bundled.append((take * w, take * v))
                    c -= take
                    k <<= 1
            items = bundled
            max_w = max(w for w, v in items)
    n = len(items)
    cap_cost = n * (cap + 1) * (total_v.bit_length() + 2)
    val_cost = n * (total_v + 1) * (max(total_w, cap).bit_length() + 2)
    if n <= 34 and min(cap_cost, val_cost) > 400000:
        ans = frontier(items, cap)
        if ans is not None:
            return ans
    if cap_cost <= val_cost:
        return dp_capacity(items, cap, total_v)
    return dp_value(items, cap, total_v, total_w, max_w)


def main():
    try:
        names = [x for x in os.listdir("/input") if x.endswith(".in")]
    except OSError:
        names = []
    if names:
        name = names[0]
        with open("/input/" + name, "rb") as f:
            data = f.read()
    else:
        name = "entry.in"
        data = sys.stdin.buffer.read()
    nums = list(map(int, data.split()))
    out = []
    if nums:
        t = nums[0]
        i = 1
        for _ in range(t):
            if i + 1 >= len(nums):
                out.append("0")
                continue
            n, cap = nums[i], nums[i + 1]
            i += 2
            seg = nums[i:i + 2 * n]
            i += 2 * n
            out.append(str(solve_case(seg[0::2], seg[1::2], cap)))
    text = "\n".join(out) + ("\n" if out else "")
    if names:
        os.makedirs("/output", exist_ok=True)
        with open("/output/" + name[:-3] + ".out", "w") as f:
            f.write(text)
    else:
        sys.stdout.write(text)


if __name__ == "__main__":
    main()
