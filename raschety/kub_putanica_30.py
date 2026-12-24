"""Настоящие размеры: клетка 12,5 мм (16 клеток в кубе 5 см), 12288 строк по 443x443 выхода = 29 млрд на куб; строка живёт в своём слое T мкм, светим сверху во все слои.
Первое приближение Борна, гауссов луч. Чужой свет = сумма по чужим строкам: попадание в окошко x рассогласование Брэгга на толщине слоя. Углы 'нониусом' Q x Q + сдвиг групп."""
import numpy as np, json, sys
from concurrent.futures import ProcessPoolExecutor
lam, n, no = .405e-6, 1.55, 443
def cross(a):
    NI, D, T, Q, NAo, seed = a; r = np.random.default_rng(seed); so = NAo / no; gr = int(np.ceil(NI / Q ** 2)); gx = int(np.ceil(gr ** .5)); w = D / 2; kz = lambda q: np.sqrt(np.maximum(n * n - (q ** 2).sum(-1), 1e-6)); O0 = np.array([.12, -NAo / 2])
    ix, iy, g = [v.ravel()[:NI] for v in np.meshgrid(np.arange(Q), np.arange(Q), np.arange(gr), indexing="ij")]; R = np.array([.75, 1.1])
    c = np.rint(np.stack([-.10 - (g % gx) * R[0] / gx, -R[1] / 2 + (g // gx) * R[1] / max(1, int(np.ceil(gr / gx)))], 1) / so) + r.integers(0, max(2, int(R[0] / gx / so)), (NI, 2)) * [-1, 1]
    KI = (c + np.stack([ix, iy], 1) / Q) * so; KI = KI + r.normal(0, .05, KI.shape) * lam / D; good = (KI ** 2).sum(1) < 1.0; X = []; Kz = kz(KI)
    for _ in range(300):
        ip = r.choice(np.flatnonzero(good)); q = O0 + r.integers(no, size=2) * so; o = q - KI[ip] + KI; t = (o - O0) / so; j = np.rint(t); dl = (t - j) * so
        # чужая строка светит в направление q' = выход j' + сдвиг; окошко ближайшего выхода камеры
        ok = ((j >= 0) & (j < no)).all(1) & good; ok[ip] = False; dz = (kz(q) - kz(KI[ip])) - (kz(o - dl) - Kz); s = 2 * np.pi * dl / lam
        X.append((np.exp(-(s ** 2).sum(1) * w * w / 2) * np.sinc(dz * T / lam) ** 2 * ok).sum())
    return dict(строк=NI, клетка_мм=D * 1e3, слой_мкм=T * 1e6, Q=Q, NA_ответа=NAo, годных=round(float(good.mean()), 2), ошибка_весов_проц=round(100 * float(np.mean(X)) ** .5, 2))
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); J = [(12288, D, T, Q, A, 1) for D in (.0125, .016) for T in (50e-6, 100e-6) for Q in (14, 18, 22) for A in (.5, .7)]
    with ProcessPoolExecutor(5) as ex: R = list(ex.map(cross, J))
    for q in sorted(R, key=lambda z: z["ошибка_весов_проц"]): print(q)
    json.dump(R, open("itog_putanica_30.json", "w", encoding="utf8"), ensure_ascii=False, indent=1)
