"""Further data for the figures: strings of a small circuit, gates outside the light cone for random pairs, occupation of the points
of a chain, pairs of strings with a common product by the difference of their layers, rank of the derivative of the precursor.
Writes sim2.json."""
import json
import math
import sys
import numpy as np

out = {}
ISW = [(0, 1, 1, 1), (0, 0, 0, 1), (1, 1, 0, 1), (0, 1, 0, 0)]      # images of X1, Z1, X2, Z2 under iSWAP, columns x1 z1 x2 z2
ONE = [((1, 0), (0, 1)), ((0, 1), (1, 0)), ((1, 1), (0, 1)), ((1, 0), (1, 1)), ((0, 1), (1, 1)), ((1, 1), (1, 0))]


def dual_gate(rng):
    """images of X1, Z1, X2, Z2 under a random gate: one-qubit Clifford gates and iSWAP"""
    a, b = ONE[rng.integers(6)], ONE[rng.integers(6)]
    L = np.zeros((4, 4), int)
    L[:2, :2] = a
    L[2:, 2:] = b
    return (L @ np.array(ISW)) % 2


def brick_strings(n, o, T, q, rng):
    """strings Q_{t,sigma} of a brickwork circuit; rows (layer, pair, x bits, z bits); o counts from 0"""
    X = np.zeros((2 * n, 2 * n), np.uint8)      # row 2a: image of X_a, row 2a+1: image of Z_a; columns 2a: x, 2a+1: z
    X[np.arange(2 * n), np.arange(2 * n)] = 1
    I, B, res = {o}, None, []
    for s in range(1, T + 1):
        before = set(I)
        for a in range((o + s - 1) % 2, n - 1, 2):
            if a in before or a + 1 in before:
                new = I | {a, a + 1}
                if B is None:
                    I = new
                    if len(I) >= q:
                        B = sorted(I)
                    continue
                idx = [2 * a, 2 * a + 1, 2 * a + 2, 2 * a + 3]
                for c in range(1, 16):
                    v = [(c >> k) & 1 for k in range(4)]
                    res.append((s, a, np.bitwise_xor.reduce(X[[idx[k] for k in range(4) if v[k]]], axis=0)))
                M = dual_gate(rng).astype(np.uint8)
                X[idx] = (M @ X[idx]) % 2
                I = new
    return res, B


# strings of a chain with 14 qubits
rng = np.random.default_rng(5)
n, o = 14, 6
res, B = brick_strings(n, o, 9, 4, rng)
pick, seen = [], set()
for s, a, v in res:
    if (s, a) not in seen and a in (4, 5, 6, 7) and s <= 9:
        seen.add((s, a))
        k = [r for r in res if r[0] == s and r[1] == a][:3]
        for r in k:
            pick.append([s, a, "".join("1XZY"[int(r[2][2 * c]) + 2 * int(r[2][2 * c + 1])] for c in range(n))])
out["letters"] = dict(n=n, B=[int(x) for x in B], rows=pick)

# gates outside the light cone for random pairs
rng = np.random.default_rng(11)
cone = {}
for n, reps in ((32, 400), (128, 200), (512, 100)):
    grid = np.round(np.linspace(0, 8, 41) * n).astype(int)
    tot = np.zeros(len(grid))
    for r in range(reps):
        T = int(grid[-1])
        inside = np.zeros(n, bool)
        inside[0] = True
        a = rng.integers(0, n, T)
        b = (a + rng.integers(1, n, T)) % n
        miss = np.zeros(T + 1)
        for t in range(T):
            if inside[a[t]] or inside[b[t]]:
                inside[a[t]] = inside[b[t]] = True
            else:
                miss[t + 1] = 1
        tot += np.cumsum(miss)[grid]
    cone[n] = [[float(g) / n, float(x) / reps / n] for g, x in zip(grid, tot)]
out["outside"] = cone

# occupation of the points of a chain
rng = np.random.default_rng(12)


def step(occ, start):
    n = occ.shape[1]
    m = (n - start) // 2
    a = occ[:, start:start + 2 * m:2]
    b = occ[:, start + 1:start + 1 + 2 * m:2]
    u = rng.random(a.shape)
    both = a & b
    na = np.where(both, u < 7 / 9, np.where(a, u < 2 / 3, b))
    nb = np.where(both, (u < 5 / 9) | (u >= 7 / 9), np.where(b, u < 2 / 3, a))
    occ[:, start:start + 2 * m:2] = na
    occ[:, start + 1:start + 1 + 2 * m:2] = nb


occ = np.zeros((40000, 100), bool)
occ[:, 49:51] = True
prof = {}
for s in range(1, 41):
    step(occ, (49 + s) % 2)
    if s in (5, 15, 40):
        prof[s] = [float(x) for x in occ.mean(0)]
out["profile"] = prof

# pairs with a common product, by the difference of the layers; chain of 20 qubits, 40 layers
rng = np.random.default_rng(13)
n, o, T, q = 20, 9, 40, 4
res, B = brick_strings(n, o, T, q, rng)
V = np.array([r[2] for r in res], dtype=np.uint8)
lay = np.array([r[0] for r in res])
mask = np.zeros(2 * n, bool)
for x in B:
    mask[2 * x] = mask[2 * x + 1] = True
w = np.where(mask, 0, 1) * (1 << np.arange(2 * n, dtype=np.int64))
P = (V.astype(np.int64) * w).sum(1)
ok = (P != 0) & (V[:, mask].any(1))
P, lay = P[ok], lay[ok]
P, f = np.unique(P, return_index=True)
lay = lay[f]
d = len(P)
iu, ju = np.triu_indices(d, 1)
v = P[iu] ^ P[ju]
order = np.argsort(v, kind="stable")
v = v[order]
eq = np.zeros(len(v) + 1, bool)
eq[1:-1] = v[1:] == v[:-1]
col = eq[1:] | eq[:-1]
dif = np.abs(lay[iu] - lay[ju])[order]
out["differences"] = dict(n=n, t=T, strings=d, pairs=int(len(v)), common=int(col.sum()),
                          hist=[int(x) for x in np.bincount(dif[col], minlength=T)],
                          all=[int(x) for x in np.bincount(dif, minlength=T)])

# rank of the derivative of the precursor at random gates, short chains
rng = np.random.default_rng(14)
PA = [np.eye(2), np.array([[0, 1], [1, 0]]), np.array([[0, -1j], [1j, 0]]), np.array([[1, 0], [0, -1]])]


def haar4():
    z = rng.normal(size=(4, 4)) + 1j * rng.normal(size=(4, 4))
    qq, r = np.linalg.qr(z)
    return qq * (np.diag(r) / abs(np.diag(r)))


def left(M, g, a, b, n):
    """apply a 4x4 matrix on the qubits a, b to the first index of M"""
    t = M.reshape((2,) * n + (-1,))
    t = np.moveaxis(t, (a, b), (0, 1))
    sh = t.shape
    t = (g @ t.reshape(4, -1)).reshape(sh)
    return np.moveaxis(t, (0, 1), (a, b)).reshape(M.shape)


def string_matrices(a, b, n):
    r = []
    for i in range(4):
        for j in range(4):
            if i or j:
                r.append(np.kron(PA[i], PA[j]))
    return r


rank = {}
for n, Ts in ((4, range(1, 21)), (5, range(1, 41)), (6, tuple(range(1, 41, 3)) + (44, 50, 60, 70, 80, 90, 100))):
    rows = []
    o = (n + 1) // 2 - 1
    for T in Ts:
        N = 2 ** n
        I = {o}
        kept = []
        for s in range(1, T + 1):
            before = set(I)
            for a in range((o + s - 1) % 2, n - 1, 2):
                if a in before or a + 1 in before:
                    I |= {a, a + 1}
                    kept.append((a, a + 1))
        M = len(kept)
        if rows and rows[-1][2] == 2 ** (2 * n - 1) and rows[-2][2] == rows[-1][2]:
            break
        g = [haar4() for _ in kept]
        V = np.eye(N, dtype=complex)
        U = [None] * len(kept)
        for t in range(len(kept) - 1, -1, -1):
            U[t] = V                                    # h_{t+1} ... h_T
            V = left(V, g[t], kept[t][0], kept[t][1], n)
        Z = np.kron(np.kron(np.eye(2 ** o), PA[3]), np.eye(2 ** (n - 1 - o)))
        Pm = V.conj().T @ Z @ V
        J = []
        for t, e in enumerate(kept):
            for s in string_matrices(e[0], e[1], n):
                zeta = U[t].conj().T @ left(U[t], s, e[0], e[1], n)
                k = zeta - Pm @ zeta @ Pm
                J.append(np.concatenate([k.real[np.triu_indices(N)], k.imag[np.triu_indices(N, 1)]]))
        sv = np.linalg.svd(np.array(J), compute_uv=False)
        r = int((sv > 1e-9 * sv[0]).sum())
        gap = float(sv[r - 1] / sv[0])
        rows.append([T, M, r, len(I)])
        print("rank n", n, "T", T, "M", M, "rank", r, "9M+3", 9 * M + 3 * len(I), "largest", 2 ** (2 * n - 1), "smallest kept %.1e" % gap, flush=True)
    rank[n] = rows
out["rank"] = rank
json.dump(out, open("sim2.json", "w"))
print("letters", len(out["letters"]["rows"]), "B", out["letters"]["B"])
print("outside", {k: v[-1] for k, v in cone.items()}, {k: 0.5 * math.log(k) for k in cone})
print("profile", {s: [round(x, 3) for x in p[50:92:5]] for s, p in prof.items()})
D = out["differences"]
print("differences", D["strings"], D["pairs"], D["common"], D["hist"][:12], sum(D["hist"][:6]) / D["common"])
