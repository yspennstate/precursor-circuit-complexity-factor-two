"""Write the figures (tikz, pgfplots) and the table of bounds from sim.json and b3.out."""
import json
import os

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))  # the paper folder
os.makedirs("figs", exist_ok=True)
sim = json.load(open("code/sim.json"))


def put(name, s):
    open("figs/%s.tex" % name, "w", encoding="utf-8", newline="\n").write(s.strip() + "\n")


def pts(p):
    return " ".join("(%.6g,%.6g)" % tuple(q[:2]) for q in p)


AX = (r"width=0.96\linewidth,height=0.74\linewidth,tick label style={font=\small},label style={font=\small},"
      r"legend style={font=\small,draw=none,fill=none},legend cell align=left")
S1 = r"black,mark=*,mark size=1.7pt"
S2 = r"black,mark=o,mark size=2pt,densely dashed,mark options={solid}"
S3 = r"black,mark=triangle*,mark size=2.2pt,dotted,mark options={solid}"

# the light cone, factors in the order of the product
n, o, L = 12, 6, 6
t = [r"\begin{tikzpicture}[x=0.52cm,y=0.33cm,every node/.style={font=\small}]"]
t += [r"\draw (-7.2,%d) -- (7.2,%d);" % (x, x) for x in range(1, n + 1)]
I = {o}
for s in range(1, L + 1):
    J = set(I)
    for x in range(1, n):
        if (x - (o + s + 1)) % 2:
            continue
        hit = x in I or x + 1 in I
        if hit:
            J |= {x, x + 1}
        col = "gray!75" if s == 1 and hit else ("gray!32" if hit else "white")
        for g in (-s, s):
            t.append(r"\draw[fill=%s] (%.2f,%.2f) rectangle (%.2f,%.2f);" % (col, g - .28, x - .3, g + .28, x + 1.3))
    I = J
t.append(r"\draw[fill=black] (-0.22,%.2f) rectangle (0.22,%.2f);" % (o - .38, o + .38))
t += [r"\node at (0,-0.3) {$W$};", r"\node at (3.5,-0.3) {$V$};", r"\node at (-3.5,-0.3) {$V^\dg$};", r"\node[left] at (-7.2,%d) {$o$};" % o]
t.append(r"\end{tikzpicture}")
put("cone", "\n".join(t))

# the cut
put("cut", r"""
\begin{tikzpicture}[x=1cm,y=1cm,every node/.style={font=\small},>=Stealth]
\draw[fill=gray!18] (0,0) rectangle (4.6,0.8); \node at (2.3,0.4) {$h_T^\dg\cdots h_1^\dg$};
\draw[fill=black] (4.75,0) rectangle (5.15,0.8); \node at (4.95,1.05) {$W$};
\draw[fill=gray!18] (5.3,0) rectangle (9.9,0.8); \node at (7.6,0.4) {$h_1\cdots h_T$};
\draw (0.9,0) rectangle (1.1,0.8); \draw (8.8,0) rectangle (9.0,0.8);
\draw[<->] (1.0,0.85) .. controls (2.6,1.85) and (7.3,1.85) .. node[above] {the same parameter} (8.9,0.85);
\draw[fill=gray!18] (1.5,-2.3) rectangle (4.7,-1.5); \node at (3.1,-1.9) {$A=g_1\cdots g_m$};
\draw[fill=gray!18] (5.1,-2.3) rectangle (8.4,-1.5); \node at (6.75,-1.9) {$B=g_{m+1}\cdots g_R$};
\draw[dashed] (4.9,-2.65) -- (4.9,-1.15);
\node (e) at (3.1,-3.0) {$\eta$}; \node (x) at (6.75,-3.0) {$\xi$};
\draw[->] (e) -- (3.1,-2.35); \draw[->] (x) -- (6.75,-2.35);
\node at (0.6,-1.9) {$P\;=$};
\end{tikzpicture}
""")

# circuit with a generic beginning
put("clifford", r"""
\begin{tikzpicture}[x=1cm,y=0.42cm,every node/.style={font=\small},>=Stealth]
\foreach \y in {1,...,8} \draw (-5.2,\y) -- (5.2,\y);
\draw[fill=gray!60] (-0.75,3.6) rectangle (0.75,5.4); \node at (0,4.5) {$w$};
\draw[fill=white] (1.1,0.6) rectangle (4.7,8.4); \node at (2.9,4.5) {$U=h_{K+1}\cdots h_T$};
\draw[fill=white] (-4.7,0.6) rectangle (-1.1,8.4); \node at (-2.9,4.5) {$U^\dg$};
\draw[decorate,decoration={brace,mirror,raise=3pt}] (5.2,3.7) -- (5.2,5.3) node[midway,right=6pt] {$B$};
\node at (0,-0.4) {generic}; \node at (2.9,-0.4) {Clifford}; \node at (-2.9,-0.4) {Clifford};
\end{tikzpicture}
""")

# one step of a hole
t = [r"\begin{tikzpicture}[x=0.62cm,y=1cm,every node/.style={font=\small}]"]
rows = [("before the gates", 0, "110000001101", 1), ("after the gates", 1, "100000000111", 1), ("next layer", 2, "100000000111", 0)]
for lab, r, occ, off in rows:
    y = -r * 0.95
    t.append(r"\node[left] at (0.2,%.2f) {%s};" % (y, lab))
    k = 1 if off else 0
    while k < 12:
        a, b = max(k, 1), min(k + 1, 12)
        act = any(occ[z - 1] == "1" for z in range(a, b + 1))
        lo, hi = (k - .38, k + 1.38)
        t.append(r"\draw[rounded corners=2pt%s] (%.2f,%.2f) rectangle (%.2f,%.2f);" % (",fill=gray!28" if act else "", max(lo, .62), y - .28, min(hi, 12.38), y + .28))
        k += 2
    if not off:
        t.append(r"\draw[rounded corners=2pt%s] (11.62,%.2f) rectangle (12.38,%.2f);" % (",fill=gray!28" if occ[11] == "1" else "", y - .28, y + .28))
    for x in range(1, 13):
        t.append(r"\draw[fill=%s] (%d,%.2f) circle (2.1pt);" % ("black" if occ[x - 1] == "1" else "white", x, y))
t.append(r"\end{tikzpicture}")
put("hole", "\n".join(t))


def raster(name, marks):
    R = sim[name]
    w, h = len(R[0]), len(R)
    t = [r"\begin{tikzpicture}[x=0.17cm,y=0.095cm,every node/.style={font=\small},>=Stealth]"]
    for s, row in enumerate(R):
        x = 0
        while x < w:
            if row[x] == "1":
                z = x
                while z < w and row[z] == "1":
                    z += 1
                t.append(r"\fill (%d,%d) rectangle (%d,%d);" % (x, -s, z, -s - 1))
                x = z
            else:
                x += 1
    t.append(r"\draw (0,0) rectangle (%d,%d);" % (w, -h))
    t.append(r"\draw[->] (-2,-4) -- node[left] {layers} (-2,%d);" % (4 - h))
    t.append(r"\node at (%.1f,3) {points of the chain};" % (w / 2))
    for s in marks:
        t.append(r"\draw[->] (%d,-%d.5) -- (%d,-%d.5);" % (w + 4, s, w + 1, s))
    t.append(r"\end{tikzpicture}")
    put(name, "\n".join(t))


raster("one", ())
raster("two", (10, 34))

# probability of an empty window
e = [(q, p) for q, p, c in sim["empty"] if c >= 10]
p2 = [(q, p) for q, p, c in sim["prod2"] if c >= 5]
p20 = [(q, p) for q, p, c in sim["prod20"] if c >= 5]
put("window", r"""
\begin{tikzpicture}
\begin{semilogyaxis}[%s,xlabel={size $q$ of the window},ylabel={probability},xmin=1,xmax=9,xtick={2,4,6,8},legend pos=south west]
\addplot[black,domain=2:8.5,samples=2] {4^(-x)}; \addlegendentry{$4^{-q}$}
\addplot[only marks,mark=*,mark size=2pt] coordinates {%s}; \addlegendentry{one string}
\addplot[only marks,mark=square,mark size=3.2pt] coordinates {%s}; \addlegendentry{product, 2 layers later}
\addplot[only marks,mark=x,mark size=4pt] coordinates {%s}; \addlegendentry{product, 20 layers later}
\end{semilogyaxis}
\end{tikzpicture}
""" % (AX, pts(e), pts(p2), pts(p20)))

# weight for random pairs
w = sim["weight"]
runs = "\n".join(r"\addplot[gray,thin%s] coordinates {%s};" % (",forget plot" if k else "", pts(r[:51]) if False else pts([q for q in r if q[0] <= 3000])) + (r" \addlegendentry{four samples}" if not k else "") for k, r in enumerate(w["runs"]))
put("weight", r"""
\begin{tikzpicture}
\begin{axis}[%s,xlabel={number of gates},ylabel={weight},xmin=0,xmax=3000,ymin=0,ymax=230,legend pos=south east]
%s
\addplot[black,very thick] coordinates {%s}; \addlegendentry{mean}
\addplot[black,dashed,domain=0:3000,samples=2] {192}; \addlegendentry{$\frac34n$}
\end{axis}
\end{tikzpicture}
""" % (AX, runs, pts([q for q in w["mean"] if q[0] <= 3000])))

# the delay
f = lambda a, x: (min(a, x) ** 2 / 2 + max(x - a, 0) * a) + (min(1 - a, x) ** 2 / 2 + max(x - 1 + a, 0) * (1 - a))
xs = [k / 40 for k in range(0, 65)]
put("delay", r"""
\begin{tikzpicture}
\begin{axis}[%s,xlabel={$t/n$},ylabel={complexity$\,/n^2$},xmin=0,xmax=1.6,ymin=0,ymax=1.4,legend pos=north west]
\addplot[black,dashed] coordinates {(0,0) (1.6,0.8)}; \addlegendentry{$V_t$}
\addplot[black,very thick] coordinates {%s}; \addlegendentry{$P_t$, $o$ in the middle}
\addplot[black] coordinates {%s}; \addlegendentry{$P_t$, $o$ at an end}
\addplot[black,dotted,thick] coordinates {(0.25,0) (0.5,0.25)};
\addplot[black,dotted,thick] coordinates {(0.5,0) (1,0.5)};
\end{axis}
\end{tikzpicture}
""" % (AX, pts([(x, f(.5, x)) for x in xs]), pts([(x, f(0, x)) for x in xs])))

# explicit bounds
rows = []
for l in open("code/b3.out", encoding="utf-8"):
    v = l.split()
    if len(v) < 10 or v[0] not in ("brick", "pairs"):
        continue
    d = {v[k]: v[k + 1] for k in range(4, len(v) - 1, 2)}
    rows.append(dict(arch=v[0], n=int(v[1]), q=int(v[2]), T=int(d["depth"]), N=int(d["N"]), M=int(d["M"]), D0=int(d["D0"]), b=int(d["b"]), low=float(d["lower"]), up=int(d["upper"])))


def bounds(name, sel, xl):
    ax = AX + r",xlabel={%s},ylabel={number of gates},legend pos=north west,xmin=0,ymin=0" % xl
    s = [r"\begin{tikzpicture}", r"\begin{axis}[%s]" % ax]
    for arch, n, q, lab in sel:
        R = [r for r in rows if (r["arch"], r["n"], r["q"]) == (arch, n, q)]
        if not R:
            print("no rows for", arch, n, q); continue
        s.append(r"\addplot[%s] coordinates {%s}; \addlegendentry{$2M-1$}" % (S2, pts([(r["T"], r["up"]) for r in R])))
        s.append(r"\addplot[%s] coordinates {%s}; \addlegendentry{lower bound}" % (S1, pts([(r["T"], r["low"]) for r in R])))
        s.append(r"\addplot[%s] coordinates {%s}; \addlegendentry{$M$}" % (S3, pts([(r["T"], r["M"]) for r in R])))
    s += [r"\end{axis}", r"\end{tikzpicture}"]
    put(name, "\n".join(s))


bounds("bchain20", [("brick", 20, 4, "")], "number of layers $t$")
bounds("bchain56", [("brick", 56, 4, "")], "number of layers $t$")
bounds("bpairs", [("pairs", 64, 4, "")], "number of gates $T$")
body = []
last = None
for r in rows:
    key = (r["arch"], r["n"], r["q"])
    if last and key != last:
        body.append(r"\addlinespace")
    last = key
    body.append(r"%s & %d & %d & %d & %d & %d & %d & %s & %d & %s\\" % ("chain" if r["arch"] == "brick" else "random pairs", r["n"], r["q"], r["T"], r["M"], r["D0"], r["b"], *((lambda v: ("%d" % v, r["up"], "%.2f" % (v / r["M"])) if v > 0 else ("--", r["up"], "--"))(int(-(-r["low"] // 1))))))
put("table", r"""
\begin{tabular}{@{}lrrrrrrrrr@{}}
\toprule
circuit & $n$ & $q$ & $t$ or $T$ & $M$ & $\abs{J_0}$ & $b$ & lower & upper & lower$/M$\\
\midrule
%s
\bottomrule
\end{tabular}
""" % "\n".join(body))
print("figures", len(os.listdir("figs")), "rows", len(rows))
