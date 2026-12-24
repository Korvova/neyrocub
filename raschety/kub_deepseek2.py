"""Путаница решёток при расстановке углов "нониусом": шаг входов = целое число шагов выходов + 1/14 шага. Чужой свет падает между окошками;
совпадения бывают лишь через 14 входов вдоль X, а там их гасит толщина (Брэгг). stopka: сколько пластин стоит на пути луча (у каждой своя полоса углов)."""
import json, sys
import numpy as np
from concurrent.futures import ProcessPoolExecutor
d, UP, lam, n = 5120, 2 * 2304 * 385, .532e-6, 1.5; no = int(np.ceil(UP ** .5)); so = .5 / no; Q = 14; ap = lam * Q / so
def cross(a):
    st, L, k, tilt = a; r = np.random.default_rng(1); nx = int(np.ceil(d / Q)); ix, iy, ip_ = [v.ravel() for v in np.meshgrid(np.arange(nx), np.arange(Q), np.arange(st), indexing="ij")]
    KI = np.stack([-.2 - ix * so * (k + 1 / Q), -.1 + iy * so * (8 + 1 / Q) + ip_ * .06], 1); O0 = np.array([.05, -.25]); kz = lambda q: np.sqrt(n * n - (q ** 2).sum(-1)); X = []; Kz = kz(KI)
    KI = KI + r.normal(0, tilt, KI.shape) * so                # углы выставлены неточно (в долях шага выходов)
    for _ in range(600):
        ip = r.integers(len(KI)); q = O0 + r.integers(no, size=2) * so; o = q - KI[ip] + KI; t = (o - O0) / so; j = np.rint(t); dl = (t - j) * so; ok = ((j >= 0) & (j < no)).all(1); ok[ip] = False
        dz = (kz(q) - kz(KI[ip])) - (kz(o - dl) - kz(KI)); X.append((np.sinc(dl[:, 0] * ap / lam) ** 2 * np.sinc(dl[:, 1] * ap / lam) ** 2 * np.sinc(dz * L / lam) ** 2 * ok).sum())
    return st, L * 1e3, k, tilt, float(np.mean(X)), float(-KI[:, 0].min())
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); print("пятно света", round(ap * 1e3, 1), "мм, выходов", no, "x", no)
    with ProcessPoolExecutor(6) as ex: R = list(ex.map(cross, [(s, L, k, t) for s in (1, 4) for L in (.005, .008) for k in (1, 2) for t in (0, .003, .01)]))
    for r in R: print(f"пластин на пути {r[0]}, толщина {r[1]:.0f} мм, шаг {r[2]}, неточность {r[3]}: чужого света {100 * r[4]:.3f}%, ошибка весов {100 * r[4] ** .5:.1f}%, край углов {r[5]:.2f}")
    open("itog_deepseek_putanica.json", "w", encoding="utf-8").write(json.dumps(R))
