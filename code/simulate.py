"""Simulations of strings for the figures: random iSWAP circuits on a chain, and circuits with random pairs. Writes sim.json."""
import json, math
import numpy as np
rng = np.random.default_rng(2026)
out = {}


def step(occ, start):
    """one layer of gates on the pairs (start, start+1), (start+2, start+3), ..."""
    n = occ.shape[1]
    m = (n - start)//2
    a = occ[:, start:start+2*m:2]; b = occ[:, start+1:start+1+2*m:2]
    u = rng.random(a.shape)
    both = a & b
    na = np.where(both, u < 7/9, np.where(a, u < 2/3, b))
    nb = np.where(both, (u < 5/9) | (u >= 7/9), np.where(b, u < 2/3, a))
    occ[:, start:start+2*m:2] = na; occ[:, start+1:start+1+2*m:2] = nb


def times_sigma(occ, x):
    """multiply by a uniformly random sigma on the points x, x+1"""
    for y in (x, x+1):
        same = rng.random(occ.shape[0]) < 1/3
        occ[:, y] = np.where(occ[:, y], ~same, True)


# pictures of one string and of a product of two strings
n = 61; rows = []
occ = np.zeros((1, n), bool); occ[0, 30:32] = True
for s in range(58):
    rows.append(''.join('1' if v else '0' for v in occ[0])); step(occ, (29 + s) % 2)
out['one'] = rows
rows = []; occ = np.zeros((1, n), bool); occ[0, 18:20] = True
for s in range(58):
    if s == 10: times_sigma(occ, 42)
    if s == 34: times_sigma(occ, 26)
    rows.append(''.join('1' if v else '0' for v in occ[0])); step(occ, (17 + s) % 2)
out['two'] = rows

# holes in the bulk, and the probability that a window is empty
n = 200; L = 90; hist = np.zeros(120); blocks = 0
emp = {q: [0, 0] for q in range(2, 33, 2)}; growth = np.zeros(L+1)
maxhole = []
for batch in range(20):
    occ = np.zeros((2000, n), bool); occ[:, 99:101] = True; mh = np.zeros(2000)
    for s in range(L):
        step(occ, (98 + s) % 2)
    act = occ[:, 0:n:2] | occ[:, 1:n:2]          # blocks of the next layer: L even, so these begin at an even point
    lo, hi = 20, 80
    A = act[:, lo:hi]; blocks += A.size
    for r in A:
        k = np.nonzero(r)[0]; d = np.diff(k) - 1
        for v in d[d > 0]: hist[v] += 1
    c = np.concatenate([np.zeros((2000, 1)), np.cumsum(A, 1)], 1)
    for q in emp:
        w = c[:, q//2:] - c[:, :-(q//2)]
        emp[q][0] += int((w == 0).sum()); emp[q][1] += w.size
out['hole'] = [[2*k, hist[k]/blocks] for k in range(1, 40) if hist[k] > 0]
out['empty'] = [[q, a/b, a] for q, (a, b) in emp.items()]

# product of two strings: the window around the second starting pair, r layers after the multiplication
for r in (2, 20):
    cnt = {q: 0 for q in range(4, 29, 4)}; tot = 0
    for batch in range(100):
        occ = np.zeros((4000, 120), bool); occ[:, 59:61] = True
        for s in range(40): step(occ, (58 + s) % 2)
        times_sigma(occ, 58 + 1 if (58 + 40) % 2 else 58)
        for s in range(40, 40 + r): step(occ, (58 + s) % 2)
        tot += 4000
        for q in cnt: cnt[q] += int((~occ[:, 59 - q//2 + 1:59 + q//2 + 1].any(1)).sum())
    out['prod%d' % r] = [[q, cnt[q]/tot, cnt[q]] for q in cnt]

# weight of a string for random pairs, exact mean and a few runs
n = 256; k = np.arange(n + 1.0)
u = 6*k*(n-k)/(5*n*(n-1)); v = 2*k*(k-1)/(5*n*(n-1))
p = np.zeros(n+1); p[2] = 1; mean = []; low = []; S = 6*n*int(math.log(n)); S = 6000
for s in range(S + 1):
    if s % 60 == 0: mean.append([s, float((p*k).sum())]); low.append([s, float(p[:n//2+1].sum())])
    q = p*(1-u-v); q[1:] += (p*u)[:-1]; q[:-1] += (p*v)[1:]; p = q
runs = []
for j in range(4):
    w = 2; tr = []
    for s in range(S + 1):
        if s % 60 == 0: tr.append([s, w])
        x = rng.random(); w += 1 if x < u[w] else (-1 if x < u[w] + v[w] else 0)
    runs.append(tr)
out['weight'] = dict(n=n, mean=mean, low=low, runs=runs)
json.dump(out, open('sim.json', 'w'))
print('hole', [(a, round(b, 6)) for a, b in out['hole']][:14]); print('empty', [(a, '%.2e' % b, c) for a, b, c in out['empty']])
print({r: [(a, '%.2e' % b, c) for a, b, c in out['prod%d' % r]] for r in (2, 20)}); print(mean[::20], low[::20])
