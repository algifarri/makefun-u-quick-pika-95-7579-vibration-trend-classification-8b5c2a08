import json, os
from statistics import median

def mad(xs, m):
    return median([abs(x - m) for x in xs]) or 1e-9

def main():
    idir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    odir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(odir, exist_ok=True)
    for fn in sorted(os.listdir(idir)):
        if not fn.endswith(".in"):
            continue
        stem = fn[:-3]
        with open(os.path.join(idir, fn), encoding="utf-8") as f:
            d = json.loads(f.read().strip())
        label, onset = solve(d["timestamps"], d["values"])
        with open(os.path.join(odir, stem + ".out"), "w", encoding="utf-8") as f:
            f.write(json.dumps({"label": label, "onset_time": onset}) + "\n")

def solve(t, v):
    n = len(t)
    vs = sorted(v)
    p5, p50 = vs[max(0, int(0.05 * (n - 1)))], vs[n // 2]
    # active vs inactive floor readings
    if p50 < 3 * max(p5, 1e-12):
        act = list(range(n))
    else:
        thr = (p5 * p50) ** 0.5
        act = [i for i in range(n) if v[i] > thr]
    ta = [t[i] for i in act]
    va = [v[i] for i in act]
    na = len(act)
    # Rule A / B
    if na < 15 or ta[-1] - ta[0] < 14:
        return "insufficient_data", None
    # despike: replace isolated glitches by neighbour median
    cl = list(va)
    for i in range(na):
        nb = [va[j] for j in (i - 2, i - 1, i + 1, i + 2) if 0 <= j < na]
        if not nb:
            continue
        m = median(nb)
        if abs(va[i] - m) > max(0.6 * m, 6 * 1.4826 * mad(nb, m)):
            cl[i] = m
    # confirmed-change scan: split with >=6 pre (>=10d) and >=7 post (>=14d)
    best, besti = 0.0, -1
    for i in range(6, na - 6):
        if ta[i - 1] - ta[0] < 10 or ta[-1] - ta[i] < 14:
            continue
        pre = cl[max(0, i - 20):i]
        post = cl[i:i + 20]
        m0, m1 = median(pre), median(post)
        if m1 <= m0:
            continue
        noise = max(1.4826 * mad(pre, m0), 0.05 * m0)
        s = (m1 - m0) / noise
        if m1 > 1.12 * m0 and s > best:
            best, besti = s, i
    if besti > 0 and best > 3.0:
        i = besti
        m0 = median(cl[max(0, i - 12):i])
        post = cl[i:]
        np_ = len(post)
        third = max(1, np_ // 3)
        mid = median(post[np_ // 3: 2 * np_ // 3]) if np_ >= 3 else post[-1]
        last = median(post[-third:])
        peak = max(post)
        onset = (ta[i - 1] + ta[i]) / 2
        # refine onset: earliest persistent crossing of the early baseline
        eb = median(cl[:max(6, na // 5)])
        en = max(1.4826 * mad(cl[:max(6, na // 5)], eb), 0.05 * eb)
        thr = eb + max(2 * en, 0.08 * eb)
        sm = [median(cl[max(0, j - 2):j + 3]) for j in range(na)]
        for j in range(max(3, i - 30), i + 1):
            if sm[j] > thr and median(sm[j:j + 8]) > thr:
                onset = (ta[j - 1] + ta[j]) / 2
                break
        if last <= m0 + 0.4 * (peak - m0) and peak >= 1.4 * m0:
            return "spike_recovery", onset
        if last >= 1.25 * mid:
            return "sustained_rise", onset
        return "step_stable", onset
    # Rule C: clear upward departure only at very end, 2-5 elevated readings
    for k in (2, 3, 4, 5):
        tail = cl[-k:]
        pre8 = cl[-k - 8:-k] if na > k + 8 else []
        base = median(cl[:-k - 8]) if na > k + 8 else median(cl)
        if len(tail) == k and pre8 and median(pre8) <= 1.2 * max(base, 1e-12) \
                and median(tail) > 1.5 * max(base, 1e-12) \
                and min(tail) > 1.2 * max(base, 1e-12):
            midp = (ta[-k - 1] + ta[-k]) / 2
            if ta[-1] - midp < 7:
                return "insufficient_data", None
    return "no_change", None

if __name__ == "__main__":
    main()
