import numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle
import model_stekla as G
Xa, ya, Xb, yb = G.data(); f = np.load(G.OUT/"okoshki_fdm.npz"); s = np.load(G.OUT/"steklo.npz")
w, b, c = f["w"], f["b"], float(f["cell"])
fig = plt.figure(figsize=(15, 11), facecolor="white")
ax = fig.add_axes([.04, .56, .92, .36]); P = 8*c + 2.5
ax.add_patch(Rectangle((-2, -2), 10*P + 1.5, 2*P + 1.5, fc="#1a1a1a"))
for q in range(20):
    ox, oy = (q % 10)*P, (1 - q//10)*P
    for i in range(64):
        y, x = divmod(i, 8); v = w[q, i]
        ax.add_patch(Rectangle((ox + (x+.5)*c - v/2, oy + (7.5-y)*c - v/2), v, v, fc="#ffd76a"))
for d in range(10): ax.text(d*P + 4*c, 2*P + .8, str(d), ha="center", fontsize=17, weight="bold")
ax.text(-3, 1.5*P, "«за»", ha="right", va="center", fontsize=14); ax.text(-3, .5*P, "«против»", ha="right", va="center", fontsize=14)
ax.set_xlim(-22, 10*P+1); ax.set_ylim(-3, 2*P+5); ax.set_aspect("equal"); ax.axis("off")
ax.set_title("Печатная пластина: больше окошко — больше вес", fontsize=18)
W = np.clip(w, 0, c)**2/c**2; rng = np.random.default_rng(1)
z = G.measure(W, b, Xb, yb, rng); pr = z.argmax(1); bad = np.flatnonzero(pr != yb)[0]
pick = [np.flatnonzero((yb == 3) & (pr == 3))[0], np.flatnonzero((yb == 7) & (pr == 7))[0], bad]
for r, i in enumerate(pick):
    y0 = .37 - r*.165
    a = fig.add_axes([.07, y0, .12, .14]); a.imshow(Xb[i].reshape(8, 8), cmap="gray"); a.axis("off")
    a = fig.add_axes([.24, y0, .7, .14]); v = z[i]; v = (v - v.min())/(v.max() - v.min())
    for d in range(10):
        a.add_patch(Circle((d, 0), .4, fc=plt.cm.inferno(.08 + .85*v[d]**2), ec="#2a8f3c" if d == pr[i] else "#999", lw=4 if d == pr[i] else 1))
        a.text(d, -.72, str(d), ha="center", fontsize=13)
    ok = pr[i] == yb[i]
    a.text(9.8, 0, f"ответ {pr[i]}\n" + ("верно" if ok else f"ошибка, было {yb[i]}"), va="center", fontsize=14, color="#2a8f3c" if ok else "#c0392b")
    a.set_xlim(-.6, 12); a.set_ylim(-.9, .5); a.set_aspect("equal"); a.axis("off")
fig.savefig(G.OUT/"itog.png", dpi=90)
