"""Лучи сквозь настоящие линзы приборов (закон преломления, сферы). Вопрос: насколько кривой фронт приходит в клетку куба.
Мера: разброс угла лучей внутри клетки 12,5 мм, в долях различимого угла lam/D = 32 мкрад (нужно меньше примерно 1; постоянный наклон клетки не считается, его убирает настройка)."""
import numpy as np, json
from scipy.optimize import minimize_scalar, minimize
lam = .405e-3; res = lam / 12.5
def bk7(l=.405): l2 = l * l; return (1 + 1.03961212 * l2 / (l2 - .00600069867) + .231792344 * l2 / (l2 - .0200179144) + 1.01046945 * l2 / (l2 - 103.560653)) ** .5
def sf5(l=.405): l2 = l * l; return (1 + 1.52481889 * l2 / (l2 - .011254756) + .187085527 * l2 / (l2 - .0588995392) + 1.42729015 * l2 / (l2 - 129.141675)) ** .5
nb, nf = bk7(), sf5()
def sph(P, d, z0, R, n1, n2):
    if abs(R) > 1e8: t = (z0 - P[:, 2]) / d[:, 2]; P = P + t[:, None] * d; N = np.tile([0, 0, -1.], (len(P), 1))
    else:
        C = np.array([0, 0, z0 + R]); L = P - C; b = (L * d).sum(1); c = (L * L).sum(1) - R * R; q = np.sqrt(b * b - c); t = -b - q if R > 0 else -b + q; P = P + t[:, None] * d; N = (P - C) / R
    m = n1 / n2; ci = -(N * d).sum(1); k = 1 - m * m * (1 - ci * ci); return P, m * d + (m * ci - np.sqrt(k))[:, None] * N
def lens(kind, f):                                                              # поверхности (z, R, n до, n после), свет слева
    if kind == "двояковыпуклая": R = 2 * (nb - 1) * f; return [(0, R, 1, nb), (8, -R, nb, 1)]
    if kind == "плоско-выпуклая": return [(0, 1e9, 1, nb), (8, -(nb - 1) * f, nb, 1)]
    return DUB[f]
def spread(S, f, dz, hx, hy, src=(0, 0)):                                       # точечный источник в фокусе + dz, клетка с центром hx, hy
    g = np.linspace(-6.25, 6.25, 9); X, Y = [v.ravel() for v in np.meshgrid(g + hx, g + hy)]; z0 = -(f + dz); d = np.stack([X - src[0], Y - src[1], np.full(X.size, f + dz + 4)], 1); d /= np.linalg.norm(d, axis=1)[:, None]; P = np.tile([*src, z0], (X.size, 1)).astype(float)
    for z, R, a, b in S: P, d = sph(P, d, z, R, a, b)
    a = d[:, :2] - d[:, :2].mean(0); return float(np.sqrt((a ** 2).sum(1).max()) / res)
cells = [(i * 12.5, j * 12.5) for i in (-1.5, -.5, .5, 1.5) for j in (-1.5, -.5, .5, 1.5)]
def worst(S, f, src=(0, 0), cs=cells): r = minimize_scalar(lambda q: max(spread(S, f, q, *c, src) for c in cs), bounds=(-.08 * f, .08 * f), method="bounded"); return r.fun, r.x
DUB = {}
def dub(f):                                                                     # склейка BK7 + SF5: подобрать три радиуса под 405 нм
    def mk(p): r1, r2, r3 = [f / v if abs(v) > 1e-6 else 1e9 for v in p]; return [(0, r1, 1, nf), (4, r2, nf, nb), (16, r3, nb, 1)]
    def cost(p):
        try: S = mk(p); v = max(spread(S, f, 0, *c) for c in ((6.25, 6.25), (18.75, 18.75), (18.75, 6.25))); return v if np.isfinite(v) else 1e6
        except Exception: return 1e6
    b = min((minimize(cost, x0, method="Nelder-Mead", options=dict(maxiter=500, xatol=1e-7, fatol=1e-5)) for x0 in ([.35, 2.0, -1.65], [.1, 1.8, -2.0], [.6, 2.4, -1.4])), key=lambda r: r.fun); DUB[f] = mk(b.x); return b.fun
if __name__ == "__main__":
    out = {}; print("показатели при 405 нм", round(nb, 4), round(nf, 4)); print("подбор склейки f200", round(dub(200), 2))
    for k in ("двояковыпуклая", "плоско-выпуклая", "склейка"):
        S = lens(k, 200); a, q = worst(S, 200); m = [max(spread(S, 200, q, *c, s) for c in cells) for s in ((2.4, 0), (4.8, 0), (4.8, 4.8))]; mid = max(spread(S, 200, q, *c) for c in cells if abs(c[0]) < 7 and abs(c[1]) < 7)
        out["читалка, линза 1 (f200), " + k] = dict(хуже_всех=round(a, 1), середина=round(mid, 1), точки_чипа_2и4_4и8_угол=[round(v, 1) for v in m]); print(k, out["читалка, линза 1 (f200), " + k])
    big = [(x, y) for x in (20, 32.5, 45, 57.5) for y in (-18.75, -6.25, 6.25, 18.75)]
    for k in ("двояковыпуклая", "плоско-выпуклая"):
        a, q = worst(lens(k, 300), 300, cs=big); out["выращиватель, линза Ø160 f300, " + k] = round(a, 1); print("выращиватель", k, round(a, 1))
    json.dump(out, open("itog_luchi_linzy.json", "w", encoding="utf8"), ensure_ascii=False, indent=1)
