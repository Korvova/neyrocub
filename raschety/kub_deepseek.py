"""Влезет ли DeepSeek-V4.1-Flash в куб 10 см. Устройство взято из config.json модели: ширина 5120, 40 слоёв, 384+1 эксперт, внутри эксперта 2304, работает 6.
Ход: ВСЕ эксперты слоя получают один и тот же вход. Значит, слой = одно место: 5120 засветов, в каждом сразу 1,77 млн весов. Обратный шаг эксперта (2304 -> 5120)
пишем задом наперёд, со стороны 5120 выходов (голограмма обратима), поэтому и там 5120 засветов, а не 887 тысяч.
1) бюджет сигнала: M/# (запас смолы на полосы) против рассеянного света; 2) путаница решёток: прямая сумма Брэгга по всем чужим решёткам."""
import json, sys
import numpy as np
from concurrent.futures import ProcessPoolExecutor
d, m_, Ly, E = 5120, 2304, 40, 385; UP, DN = 2 * m_ * E, m_ * E; W = d * (UP + DN) * Ly; lam = .532e-6; n = 1.5
def err(V, Mmm, s5, k=1, L=.008, bal=.7):          # V см3 на всю модель, M/# на мм, доля рассеянного света на 5 мм пути
    A = V * 1e-6 / (2 * Ly * k * L); M = Mmm * L * 1e3 * bal; o = []
    for No in (UP, DN):
        f = min((M / d) ** 2, .3) / (No / k)             # доля света в одном выходе
        sc = s5 * L / .005 / (2 * np.pi) * lam ** 2 / A  # рассеянный свет (в полусферу) в том же пятне
        o.append((sc / f) ** .5)
    return max(o), A * 1e4, f
def cross(a):                                             # доля чужого света: вход i' читает все чужие решётки (i, o)
    Nin, L, mm, seed = a; r = np.random.default_rng(seed); side = int(np.ceil(Nin ** .5)); g = np.arange(side); ap = mm * 1e-3; no = int(np.ceil(UP ** .5)); so = .5 / no
    KI = np.stack(np.meshgrid(g, g), -1).reshape(-1, 2)[:Nin] * .2 / side + r.uniform(-.5, .5, (Nin, 2)) * .1 / side + [-.45, -.1]     # входы: чуть сбитая решётка углов
    kz = lambda q: np.sqrt(n * n - (q ** 2).sum(-1)); X = []
    for _ in range(400):
        ip = r.integers(Nin); q = np.array([.05, -.25]) + r.integers(no, size=2) * so; o = q - KI[ip] + KI; t = (o - [.05, -.25]) / so; j = np.rint(t); dl = (t - j) * so
        ok = ((j >= 0) & (j < no)).all(1); ok[ip] = False; dz = (kz(q) - kz(KI[ip])) - (kz(o - dl) - kz(KI))
        X.append((np.sinc(dl[:, 0] * ap / lam) ** 2 * np.sinc(dl[:, 1] * ap / lam) ** 2 * np.sinc(dz * L / lam) ** 2 * ok).sum())
    return Nin, L * 1e3, mm, float(np.mean(X))
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); R = {"весов, млрд": round(W / 1e9), "засветов": 2 * Ly * d, "весов за засвет": [UP, DN]}
    print(R, "| суток при 1 засвете в секунду:", round(2 * Ly * d / 86400, 1))
    R["ошибка"] = []
    for nm, M in (("рекордная, M/# 42 на мм", 42), ("хорошая, 20", 20), ("средняя, 10", 10), ("домашняя PQ/PMMA, около 2", 2)):
        for s in (.003, .01, .03):
            row = {"смола": nm, "муть на 5 мм": s, **{f"{V} см3": round(100 * err(V, M, s)[0], 1) for V in (160, 320, 1000)}}; R["ошибка"].append(row); print(row)
    print("место, см2 при 320 см3:", round(err(320, 20, .01)[1], 1), "| доля света в пятне:", err(320, 20, .01)[2])
    with ProcessPoolExecutor(6) as ex: R["путаница"] = list(ex.map(cross, [(N, L, 20, 1) for N in (5120, 5120 * 4) for L in (.002, .005, .008)]))
    for r in R["путаница"]: print(f"углов {r[0]}, толщина {r[1]:.0f} мм: чужого света {100 * r[3]:.2f}% от полезного, ошибка {100 * r[3] ** .5:.1f}%")
    open("itog_deepseek.json", "w", encoding="utf-8").write(json.dumps(R, ensure_ascii=False, indent=1))
