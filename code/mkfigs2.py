"""Write the figures that use sim2.json: strings, light cone of random pairs, defects of the bound, rank of the derivative, time folds."""
import json
import math
import os

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))  # the paper folder
os.makedirs("figs", exist_ok=True)
sim = json.load(open("code/sim2.json"))


def put(name, s):
    open("figs/%s.tex" % name, "w", encoding="utf-8", newline="\n").write(s.strip() + "\n")


def pts(p):
    return " ".join("(%.6g,%.6g)" % tuple(q[:2]) for q in p)


def axis(name, kind, opts, body):
    put(name, "\n".join([r"\begin{tikzpicture}",
                         r"\begin{%s}[width=0.96\linewidth,height=0.74\linewidth,tick label style={font=\small},label style={font=\small},"
                         r"legend style={font=\small,draw=none,fill=none},legend cell align=left,%s]" % (kind, opts)] + body
                        + [r"\end{%s}" % kind, r"\end{tikzpicture}"]))


# strings of a small circuit
d = sim["letters"]
n, B, rows = d["n"], d["B"], d["rows"]
groups = []
for s, a, w in rows:
    if not groups or groups[-1][:2] != [s, a]:
        groups.append([s, a, []])
    groups[-1][2].append(w)
groups = [g for g in groups if g[0] >= 4][:9]
t = [r"\begin{tikzpicture}[x=0.5cm,y=0.36cm,every node/.style={font=\footnotesize}]"]
H = sum(len(g[2]) for g in groups) + 0.6 * (len(groups) - 1)
t.append(r"\fill[gray!22] (%.2f,0.7) rectangle (%.2f,%.2f);" % (min(B) + 0.5, max(B) + 1.5, -H + 0.3))
y = 0.0
for s, a, W in groups:
    t.append(r"\draw (%.2f,%.2f) rectangle (%.2f,%.2f);" % (a + 0.55, y + 0.5, a + 2.45, y - len(W) + 0.5))
    t.append(r"\node[left] at (0.4,%.2f) {layer %d};" % (y - (len(W) - 1) / 2, s))
    for w in W:
        for x, c in enumerate(w):
            t.append(r"\node at (%d,%.2f) {%s};" % (x + 1, y, r"$\cdot$" if c == "1" else "$%s$" % c))
        y -= 1
    y -= 0.6
t.append(r"\node at (%.2f,1.3) {$B$};" % ((min(B) + max(B)) / 2 + 1))
t.append(r"\end{tikzpicture}")
put("letters", "\n".join(t))

# gates outside the light cone
body = []
for k, st in (("32", "black,densely dotted,thick"), ("128", "black,densely dashed"), ("512", "black,thick")):
    lim = sum((int(k) - j - 1) / (2 * j) for j in range(1, int(k))) / int(k)
    body += [r"\addplot[%s] coordinates {%s}; \addlegendentry{$n=%s$}" % (st, pts(sim["outside"][k]), k),
             r"\addplot[gray,thin,forget plot,domain=0:8,samples=2] {%.5f};" % lim]
axis("outside", "axis", r"xlabel={$T/n$},ylabel={gates outside, divided by $n$},xmin=0,xmax=8,ymin=0,ymax=4.6,legend columns=3,legend style={font=\footnotesize,at={(0.45,1.03)},anchor=south},"
     r"legend style={/tikz/every even column/.append style={column sep=2mm}}", body)

# rank of the derivative
body = []
for k, m in (("4", "triangle*"), ("5", "square*"), ("6", "*")):
    R = sorted({(r[1], r[2]) for r in sim["rank"][k]})
    body.append(r"\addplot[black,only marks,mark=%s,mark size=1.5pt] coordinates {%s}; \addlegendentry{$n=%s$}" % (m, pts(R), k))
    body.append(r"\addplot[gray,thin,forget plot,domain=1:250,samples=2] {%d};" % 2 ** (2 * int(k) - 1))
body.append(r"\addplot[black,dashed,domain=1:250,samples=60] {9*x}; \addlegendentry{$9M$}")
axis("rank", "loglogaxis", r"xlabel={$M$},ylabel={rank $D$},xmin=0.9,xmax=300,ymin=5,ymax=4000,legend pos=south east", body)

# explicit bounds
rows = []
for l in open("code/b3.out", encoding="utf-8"):
    v = l.split()
    if len(v) > 9 and v[0] in ("brick", "pairs") and v[2] == "4":
        e = {v[k]: v[k + 1] for k in range(4, len(v) - 1, 2)}
        rows.append((v[0], int(v[1]), int(e["M"]), int(e["D0"]), int(e["b"]), float(e["lower"])))
fam = [("brick", 20, "chain, $n=20$", "black,mark=*,mark size=1.7pt"), ("brick", 56, "chain, $n=56$", "black,mark=o,mark size=1.9pt,densely dashed,mark options={solid}"),
       ("pairs", 32, "pairs, $n=32$", "black,mark=triangle*,mark size=2.1pt,dotted,mark options={solid}"), ("pairs", 64, "pairs, $n=64$", "black,mark=square,mark size=1.8pt,dashdotted,mark options={solid}")]
axis("ratio", "axis", r"xlabel={$M$},ylabel={lower bound divided by $M$},xmin=0,xmax=1400,ymin=0,ymax=2.15,xtick={0,400,800,1200},legend pos=south east",
     [r"\addplot[%s] coordinates {%s}; \addlegendentry{%s}" % (st, pts([(r[2], r[5] / r[2]) for r in rows if r[:2] == (a, m) and r[5] > 0]), lab) for a, m, lab, st in fam]
     + [r"\addplot[gray,thin,domain=0:1400,samples=2] {1};", r"\addplot[gray,thin,domain=0:1400,samples=2] {2};"])
axis("defects", "loglogaxis", r"xlabel={$M$},ylabel={number},xmin=45,xmax=1700,ymin=60,ymax=60000,width=0.93\linewidth,legend columns=2,legend style={font=\footnotesize,at={(0.45,1.03)},anchor=south}",
     [r"\addplot[black,only marks,mark=*,mark size=1.7pt] coordinates {%s}; \addlegendentry{$b$, chain}" % pts([(r[2], r[4]) for r in rows if r[0] == "brick"]),
      r"\addplot[black,only marks,mark=o,mark size=1.9pt] coordinates {%s}; \addlegendentry{$b$, pairs}" % pts([(r[2], r[4]) for r in rows if r[0] == "pairs"]),
      r"\addplot[black,only marks,mark=triangle*,mark size=2.1pt] coordinates {%s}; \addlegendentry{$9M-\abs{J_0}$, chain}" % pts([(r[2], 9 * r[2] - r[3]) for r in rows if r[0] == "brick"]),
      r"\addplot[black,only marks,mark=triangle,mark size=2.1pt] coordinates {%s}; \addlegendentry{$9M-\abs{J_0}$, pairs}" % pts([(r[2], 9 * r[2] - r[3]) for r in rows if r[0] == "pairs"]),
      r"\addplot[black,dashed,domain=50:1500,samples=2] {9*x}; \addlegendentry{$9M$}"])

# pairs with a common product
h = sim["differences"]
a, c = h["hist"], h["all"]
A, C = sum(a), sum(c)
st = lambda v, N: pts([(k - 0.5, x / N) for k, x in enumerate(v)] + [(len(v) - 0.5, 0)])
axis("common", "axis", r"xlabel={difference of the layers},ylabel={share of the pairs},xmin=-0.5,xmax=25,ymin=0,ymax=0.25,ytick={0,0.1,0.2},yticklabel style={/pgf/number format/fixed},legend pos=north east",
     [r"\addplot[const plot,black,thick] coordinates {%s}; \addlegendentry{with a common product}" % st(a, A),
      r"\addplot[const plot,black,densely dotted,thick] coordinates {%s}; \addlegendentry{all pairs}" % st(c, C)])

# occupation of a chain
body = []
for k, st in (("5", "black,densely dotted,thick"), ("15", "black,densely dashed"), ("40", "black,thick")):
    p = sim["profile"][k]
    body.append(r"\addplot[%s] coordinates {%s}; \addlegendentry{%s layers}" % (st, pts([(x + 1, v) for x, v in enumerate(p)]), k))
axis("profile", "axis", r"xlabel={point of the chain},ylabel={probability},xmin=1,xmax=100,ymin=0,ymax=1.1,ytick={0,0.5,1},width=0.9\linewidth,legend columns=3,"
     r"legend style={at={(0.5,1.03)},anchor=south,/tikz/every even column/.append style={column sep=1mm}}", body)

# several precursors
put("folds", r"""
\begin{tikzpicture}[x=1cm,y=0.62cm,every node/.style={font=\small},>=Stealth]
\draw[->] (0,-4.6) -- (9.4,-4.6) node[right] {time};
\foreach \x/\l in {0/0,3/s_2,6/s_1,8/s_3} {\draw (\x,-4.5) -- (\x,-4.7) node[below] {$\l$};}
\draw[dotted] (3,-4.5) -- (3,-1.2); \draw[dotted] (6,-4.5) -- (6,-0.2); \draw[dotted] (8,-4.5) -- (8,-2.2);
\draw[->] (0,0) -- (3.2,0); \draw (3.1,0) -- (6,0) .. controls (6.35,0) and (6.35,-1) .. (6,-1);
\draw[->] (6,-1) -- (4.4,-1); \draw (4.5,-1) -- (3,-1) .. controls (2.65,-1) and (2.65,-2) .. (3,-2);
\draw[->] (3,-2) -- (5.6,-2); \draw (5.5,-2) -- (8,-2) .. controls (8.35,-2) and (8.35,-3) .. (8,-3);
\draw[->] (8,-3) -- (3.9,-3); \draw (4,-3) -- (0,-3);
\draw[fill=black] (6.26,-0.5) circle (2pt) node[right=2pt] {$W_1$};
\draw[fill=black] (2.74,-1.5) circle (2pt) node[left=2pt] {$W_2$};
\draw[fill=black] (8.26,-2.5) circle (2pt) node[right=2pt] {$W_3$};
\draw[gray!70,line width=3.5pt,opacity=0.6] (5.1,0) -- (6,0) .. controls (6.35,0) and (6.35,-1) .. (6,-1) -- (5.1,-1);
\draw[gray!70,line width=3.5pt,opacity=0.6] (3.9,-1) -- (3,-1) .. controls (2.65,-1) and (2.65,-2) .. (3,-2) -- (3.9,-2);
\draw[gray!70,line width=3.5pt,opacity=0.6] (7.1,-2) -- (8,-2) .. controls (8.35,-2) and (8.35,-3) .. (8,-3) -- (7.1,-3);
\end{tikzpicture}
""")
print("letters", len(groups), "ranks", {k: v[-1] for k, v in sim["rank"].items()}, "near", sum(a[:6]) / A, sum(c[:6]) / C)
