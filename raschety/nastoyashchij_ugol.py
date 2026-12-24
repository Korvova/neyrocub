"""Путаница этажей в НАСТОЯЩЕЙ геометрии приборов: лучи под +-15,3 град в воздухе, разброс углов задаёт экран 17 мкм и уменьшающая линза xM.
Прежний kub_etazhi_30.py брал разброс углов в 5-20 раз шире, чем даёт экран. Клетка 12,5 мм (16 столбов), 405 нм, Борн.
Раскладка: ответы - сетка, по y реже; входы заполняют промежутки по y и идут по x (там их различает толщина T = на какую глубину подряд повторена одна картинка)."""
import numpy as np, json, sys
from concurrent.futures import ProcessPoolExecutor
n, lam, D = 1.5, .405e-6, .0125; S = np.sin(np.radians(15.3)); w = D / 2; res = lam / D
kz = lambda x, y: np.sqrt(n * n - x * x - y * y)
def run(a):
    M, T, W = a; h = lam / (2 * 17e-6 / M); best = None                      # h - половина разброса синуса
    for g in (1.0, 1.3):
        st = g * res; N = int(2 * h / st)                                    # различимых мест по одной оси
        for ny in (4, 16, 64, 256):                                          # входов в промежутке по y
            noy = N // ny; no = N * noy
            if noy < 2: continue
            nx = int(np.ceil(W / 16 / no / ny))                              # входов по x
            if nx > N: continue
            X = -S - h + (np.arange(nx) + .5) * 2 * h / nx; r = np.random.default_rng(1); e = []
            for _ in range(160):
                ix, iy = r.integers(nx), r.integers(ny); qx = S - h + (r.integers(N) + .5) * st; qy = (r.integers(noy) - noy / 2) * ny * st
                yi = (iy - ny / 2) * st; Y = (np.arange(ny) - ny / 2) * st; ox = qx - X[ix] + X; oy = qy - yi + Y           # какие чужие решётки шлют свет в наше окошко
                tx = (ox - (S - h)) / st - .5; jx = np.rint(tx); dx = (tx - jx) * st; okx = (jx >= 0) & (jx < N)
                ty = oy / (ny * st) + noy / 2; jy = np.rint(ty); dy = (ty - jy) * ny * st; oky = (jy >= 0) & (jy < noy)
                A = np.exp(-(2 * np.pi * dx / lam * w) ** 2 / 2)[:, None] * np.exp(-(2 * np.pi * dy / lam * w) ** 2 / 2)[None] * okx[:, None] * oky[None]
                z = kz(qx, qy) - kz(X[ix], yi) - kz(ox - dx, 0)[:, None] + kz(X, 0)[:, None] + ((oy - dy) ** 2 / (2 * n))[None] - (Y ** 2 / (2 * n))[None]
                A = A * np.sinc(z * T / lam) ** 2; A[ix, iy] = 0; e.append(A.sum())
            v = dict(уменьшение=M, млрд=W / 1e9, T_мм=T * 1e3, путаница_проц=round(100 * float(np.mean(e)) ** .5, 1), входов=nx * ny, ответов=no, вспышек_млн=round(16 * nx * ny * T / 50e-6 / 1e6, 1))
            if best is None or v["путаница_проц"] < best["путаница_проц"]: best = v
    return best or dict(уменьшение=M, млрд=W / 1e9, T_мм=T * 1e3, путаница_проц=None)
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); J = [(M, T, W) for W in (1e9, 3e9, 30e9, 60e9) for M in (1, 2, 4, 6) for T in (4e-4, 2e-3, 1e-2, 5e-2)]
    with ProcessPoolExecutor(4) as ex: R = list(ex.map(run, J))
    for r in R: print(*r.values())
    json.dump(R, open("itog_nastoyashchij_ugol.json", "w", encoding="utf8"), ensure_ascii=False, indent=1)
