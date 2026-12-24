"""ВНИМАНИЕ: углы лучей здесь шире, чем даёт экран принтера; верная ёмкость в skolko_vlezet.py.
29 млрд в одном кубе 5 см, настоящие размеры, первое приближение Борна. T - на какую высоту подряд повторена одна картинка (слой печати 50 мкм).
сверху: 16 клеток 12,5 мм, 12288 строк в клетке, 405 нм. сбоку: 24 коридора 50 x 12,5 x 8 мм, 8192 строки, чтение красным 650 нм (запись 405 нм сверху двумя лучами под ~19 и ~71 град: та же решётка)."""
import numpy as np, json, sys
from concurrent.futures import ProcessPoolExecutor
n, no = 1.55, 443; kz = lambda q: np.sqrt(np.maximum(n * n - (q ** 2).sum(-1), 1e-6))
def probe(f, NI, seed): r = np.random.default_rng(seed); return round(100 * float(np.mean([f(r, r.integers(NI)) for _ in range(250)])) ** .5, 1)
def top(a):
    NI, T, Q = a; lam, D, NAo = .405e-6, .0125, .5; so = NAo / no; r = np.random.default_rng(1); gr = int(np.ceil(NI / Q ** 2)); gx = int(np.ceil(gr ** .5)); O0 = np.array([.12, -.25]); w = D / 2
    ix, iy, g = [v.ravel()[:NI] for v in np.meshgrid(np.arange(Q), np.arange(Q), np.arange(gr), indexing="ij")]; c = np.rint(np.stack([-.1 - (g % gx) * .75 / gx, -.55 + (g // gx) * 1.1 / max(1, int(np.ceil(gr / gx)))], 1) / so) + r.integers(0, max(2, int(.75 / gx / so)), (NI, 2)) * [-1, 1]
    KI = (c + np.stack([ix, iy], 1) / Q) * so; Kz = kz(KI)
    def f(r, ip):
        q = O0 + r.integers(no, size=2) * so; o = q - KI[ip] + KI; t = (o - O0) / so; j = np.rint(t); dl = (t - j) * so; ok = ((j >= 0) & (j < no)).all(1); ok[ip] = False
        dz = kz(q) - Kz[ip] - kz(o - dl) + Kz; return (np.exp(-((2 * np.pi * dl / lam) ** 2).sum(1) * w * w / 2) * np.sinc(dz * T / lam) ** 2 * ok).sum()
    return dict(свет="сверху", строк=NI, млрд=round(16 * NI * no * no * .75 / 1e9, 1), T_мм=T * 1e3, Q=Q, ошибка_проц=probe(f, NI, 2), вспышек_млн=round(16 * NI * T / 50e-6 / 1e6, 2))
def side(a):
    NI, T, nz = a; lam, Ly, Lx = .65e-6, .0125, .05; NAo = .5; so = NAo / no; ny = int(np.ceil(NI / nz)); Q = 14; w = Ly / 2; wx = Lx / 2; O0 = np.array([-.25, -.25])
    iy, iz = [v.ravel()[:NI] for v in np.meshgrid(np.arange(ny), np.arange(nz), indexing="ij")]; Y = ((iy - ny // 2) * (1 + 1 / Q)) * so * max(1, int(.3 / so / ny)); Zz = (iz - nz / 2) * .12 / nz; KX = np.sqrt(n * n - Y ** 2 - Zz ** 2)
    def f(r, ip):
        q = O0 + r.integers(no, size=2) * so; ox = q[0] - KX[ip] + KX; oy = q[1] - Y[ip] + Y; t = np.stack([ox, oy], 1) - O0; j = np.rint(t / so); d = t - j * so; ok = ((j >= 0) & (j < no)).all(1); ok[ip] = False
        o = np.stack([ox, oy], 1) - d; dz = kz(q) - Zz[ip] - kz(o) + Zz; s = 2 * np.pi * d / lam; return (np.exp(-(s[:, 0] * wx) ** 2 / 2 - (s[:, 1] * w) ** 2 / 2) * np.sinc(dz * T / lam) ** 2 * ok).sum()
    return dict(свет="сбоку", строк=NI, млрд=round(24 * NI * no * no * .75 / 1e9, 1), T_мм=T * 1e3, nz=nz, ошибка_проц=probe(f, NI, 2), вспышек_млн=round(24 * NI * T / 50e-6 / 1e6, 2))
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    with ProcessPoolExecutor(6) as ex: R = list(ex.map(top, [(N, T, Q) for N in (512, 2048, 12288) for T in (50e-6, 4e-4, 2e-3) for Q in (22, 26)])) + list(ex.map(side, [(N, T, z) for N in (1024, 8192) for T in (50e-6, 4e-4, 2e-3, 8e-3) for z in (32, 128, 512)]))
    B = {}
    for q in R: key = (q["свет"], q["млрд"], q["T_мм"]); B[key] = min(B.get(key, q), q, key=lambda v: v["ошибка_проц"])
    for q in B.values(): print(q)
    r = np.random.default_rng(4); m = 40000; lu = lambda a, b: np.exp(r.uniform(np.log(a), np.log(b), m)); n1, h = lu(.0002, .003), lu(.005, .2); M = np.pi * n1 * np.sqrt(.05 * .008) / .65e-6 * .7; e = np.sqrt(h * 3 * (.405 / .65) ** 4 / (2 * np.pi) * (.65e-6) ** 2 / (.05 * .0125) / (np.minimum((M / 8192) ** 2, .3) / 196608)); mu = np.percentile(100 * e, [10, 50, 90]).round(1).tolist(); print("муть сбоку красным, ошибка %", mu)
    json.dump(dict(luchshie=list(B.values()), mut_sboku=mu), open("itog_etazhi_30.json", "w", encoding="utf8"), ensure_ascii=False, indent=1)
