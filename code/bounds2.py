"""Explicit lower bounds for the complexity of precursors at special (Clifford) points; exact counting of bad pairs in little memory.
usage: bounds2.py ARCH n q seed T1,T2,...     ARCH = pairs | brick
bad pair {i,j}: another pair has the same product outside B, or p_i = p_j and P_i, P_j commute.
b = least integer with b(b-1)/2 - bad > 9M + 3n;  lower = (2 D0 - 2 b - 6 n - 13)/9."""
import sys, numpy as np
arch, n, q, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]); Ts = [int(x) for x in sys.argv[5].split(',')]
def sp(u, v): return (u[0]*v[1]+u[1]*v[0]+u[2]*v[3]+u[3]*v[2]) % 2
vecs = [np.array([(k >> i) & 1 for i in range(4)]) for k in range(1, 16)]
def rand_clifford(rng):
    a = vecs[rng.integers(15)]
    c = [v for v in vecs if sp(a, v) == 1]; b = c[rng.integers(len(c))]
    c = [v for v in vecs if sp(a, v) == 0 and sp(b, v) == 0]; d = c[rng.integers(len(c))]
    c = [v for v in c if sp(d, v) == 1]; e = c[rng.integers(len(c))]
    return [a, b, d, e]
one = [np.array(m) for m in ([[1,0],[0,1]], [[0,1],[1,0]], [[1,1],[0,1]], [[1,0],[1,1]], [[0,1],[1,1]], [[1,1],[1,0]])]
ISW = [np.array([0,1,1,1]), np.array([0,0,0,1]), np.array([1,1,0,1]), np.array([0,1,0,0])]
def rand_dual(rng):
    L = np.zeros((4, 4), int); L[:2, :2] = one[rng.integers(6)]; L[2:, 2:] = one[rng.integers(6)]
    return [sum(L[i, k]*ISW[k] for k in range(4)) % 2 for i in range(4)]
def xor(*r):
    x = z = 0
    for s in r: x ^= s[0]; z ^= s[1]
    return (x, z)
def strings(T):
    rng = np.random.default_rng(seed); gates = []
    if arch == 'pairs':
        S0 = 0
        for _ in range(T): a, b = rng.choice(n, 2, replace=False); gates.append((int(a), int(b)))
    else:
        S0 = n//2 - 1
        for s in range(T): gates += [(a, a+1) for a in range((S0+s) % 2, n-1, 2)]
    I = {S0}; kept = []; K = None
    for g in gates:
        k = (g[0] in I) or (g[1] in I)
        if k: I |= set(g)
        kept.append(k)
        if len(I) >= q and K is None: K = len(kept); B = sorted(I)
    X = [(1 << a, 0) for a in range(n)]; Z = [(0, 1 << a) for a in range(n)]; rows = []
    rng = np.random.default_rng(seed + 10**6)
    for idx, (a, b) in enumerate(gates):
        if idx < K: continue
        if arch == 'pairs' or kept[idx]:
            la = [X[a], Z[a], xor(X[a], Z[a])]; lb = [X[b], Z[b], xor(X[b], Z[b])]
            rows += [xor(u, v) for u in la for v in lb] + la + lb
        im = rand_clifford(rng) if arch == 'pairs' else rand_dual(rng)
        old = [X[a], Z[a], X[b], Z[b]]
        X[a], Z[a], X[b], Z[b] = [xor(*[old[k] for k in range(4) if v[k]]) for v in im]
    return np.array(rows, dtype=np.uint64), B, sum(kept), len(I), len(gates)
def popodd(x):
    for s in (32, 16, 8, 4, 2, 1): x = x ^ (x >> np.uint64(s))
    return (x & np.uint64(1)).astype(bool)
for T in Ts:
    R, B, M, nI, N = strings(T)
    mB = np.uint64(sum(1 << a for a in B)); inB, out = R & mB, R & ~mB
    ok = (inB != 0).any(1) & (out != 0).any(1); inB, out = inB[ok], out[ok]
    _, f = np.unique(out, axis=0, return_index=True); inB, out = inB[f], out[f]; D0 = len(f)
    _, cl = np.unique(inB, axis=0, return_inverse=True); cl = cl.ravel()
    rng = np.random.default_rng(7); H = rng.integers(0, 2**63, size=(2, 64), dtype=np.uint64)*np.uint64(2) + rng.integers(0, 2, size=(2, 64), dtype=np.uint64)
    h = np.zeros(D0, dtype=np.uint64)
    for c in range(2):
        for a in range(n): h ^= np.where((out[:, c] >> np.uint64(a)) & np.uint64(1), H[c, a], np.uint64(0))
    tot = D0*(D0-1)//2; parts = max(1, tot//3000000 + 1); nb = nc = ns = 0
    for c in range(parts):
        hs, sm = [], []
        for i in range(D0-1):
            v = h[i] ^ h[i+1:]; m = (v % np.uint64(parts)) == c
            j = np.nonzero(m)[0]
            if len(j):
                hs.append(v[j]); j = j+i+1; s = cl[j] == cl[i]
                k = np.nonzero(s)[0]
                if len(k):
                    jj = j[k]; s[k] = ~popodd((out[jj, 0] & out[i, 1]) ^ (out[jj, 1] & out[i, 0]))
                sm.append(s)
        hs = np.concatenate(hs); sm = np.concatenate(sm); o = np.argsort(hs); hs = hs[o]; sm = sm[o]
        eq = np.zeros(len(hs)+1, bool); eq[1:-1] = hs[1:] == hs[:-1]; col = eq[1:] | eq[:-1]
        nc += int(col.sum()); ns += int(sm.sum()); nb += int((col | sm).sum())
    Dm = 9*M + 3*n; b = int(np.sqrt(2*(nb+Dm)))
    while b*(b-1)//2 - nb <= Dm: b += 1
    low = (2*D0 - 2*b - 6*n - 13)/9
    print(arch, n, q, seed, 'depth', T, 'N', N, 'M', M, 'D0', D0, 'cl %.5f' % (ns/tot), 'col %.5f' % (nc/tot), 'b', b, 'lower %.1f' % low, 'upper', 2*M-1, 'ratio %.3f' % (low/M), flush=True)
