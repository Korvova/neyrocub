"""Чат-куб (722 засвета, 1,1 млн решёток) внутри куска 'эпоксидка + смола для принтера', запись и чтение 405 нм.
Считается: свет гаснет в глубину (глубина Dp), смола расходуется послойно, отвердитель съедает часть акрилата ещё до записи,
усадка расстраивает решётки (Брэгг, фаза у каждой своя), муть светит в камеру. Чего мы не знаем, берётся случайно из широкого диапазона.
НЕ учтено: решётки от рассеянного света, неровная усадка, пузыри, уход жидкой смолы (для чистой смолы это отдельная беда), дрожь сверх 15 град."""
import json, sys, time, numpy as np, torch
from concurrent.futures import ProcessPoolExecutor
from kub_chat2 import *
lam, n = .405, 1.55; K0 = 2 * np.pi * n / lam; p = .01 * K0; NO = V * R_
def dirs(cx, nx, m, px): i = np.arange(m); x = (i % nx - nx / 2) * px + cx; y = (i // nx - nx / 4) * px; return x, y
KZ = lambda x, y: np.sqrt(K0 ** 2 - x ** 2 - y ** 2)
def A(L, Dp, e, plate, fix, F=30.):      # L, Dp в мкм; e = объёмная усадка всего куска от записи; -> поправка каждой решётки и полезная толщина
    z = (np.arange(200) + .5) / 200 * L; a = np.exp(-z / Dp); D = np.concatenate([[0], np.geomspace(1e-5, F, 6000)]); S = np.array([(1 - np.exp(-d * a)).mean() for d in D]) * L
    dm = np.interp(np.linspace(0, .95 * S[-1], NI + 1), S, D); C = np.exp(-dm[:, None] * a[None]); g = (C[:-1] - C[1:]) * L / 200      # строки одинаковой силы
    order = np.random.permutation(NI); et, ez = (0, e) if plate else (e / 3, e / 3)
    ix, iy = dirs(-.26 * K0, 38, NI, p * (1 + 1 / 38)); ox, oy = dirs(.26 * K0, 40, NO, p); iz, oz = KZ(ix, iy), KZ(ox, oy); out = np.zeros((NI, NO), np.complex64)
    for q, i in enumerate(order):
        left = 1 - .95 * q / NI
        def dl(d, j): X = ix[i] + d + (ox[j] - ix[i]) * (1 + et * left); Y = iy[i] + (oy[j] - iy[i]) * (1 + et * left); return KZ(X, Y) - KZ(ix[i] + d, iy[i]) - (oz[j] - iz[i]) * (1 + ez * left)
        d = 0.
        if fix:
            J = np.arange(0, NO, 71); w = max(.2 * abs(e) * K0, 1e-6)
            for m in (161, 41): G = d + np.linspace(-w, w, m); P = [(np.abs(np.exp(1j * np.outer(dl(t, J), z[::4])) @ g[q][::4]) ** 2).sum() for t in G]; d = G[int(np.argmax(P))]; w /= 60
        r = np.exp(1j * np.outer(dl(d, np.arange(NO)), z).astype(np.float32)) @ g[q].astype(np.float32); out[i] = r * np.exp(-1j * np.angle(r.sum())) if fix else r
    return out / g.sum(1).mean(), g.sum()
def one(a):
    nm, L, frac, Dp1, n1, liv, sh, haze, fix, plate, sd = a; torch.set_num_threads(1); torch.manual_seed(sd); np.random.seed(sd)
    B, Su = A(L * 1e3, Dp1 / frac * 1e3, sh * frac * liv, plate, fix); M = np.pi * n1 * frac * liv * Su / lam / .966; k = float(np.mean(np.abs(B) ** 2))
    sig = (M / NI) ** 2 * k / NO; sc = haze * 3 * (3 * lam / (n * 1e4)) ** 2 / (4 * np.pi); er = (sc / sig) ** .5
    z = np.load("kub_chat_10.npz"); c = Cube(); c.E.weight.data = torch.tensor(z["E"].astype(np.float32)); c.p.data = torch.tensor(float(z["p"]))
    with torch.no_grad(): W = torch.view_as_complex(torch.tensor(z["P"].astype(np.float32))) * torch.tensor(B.astype(np.complex64)); c.W = c.damage(W, 15., .3, min(er, 30)); ok = score(c, tests()["новая формулировка"])[0]
    return dict(кусок=nm, верно=ok, сила=round(M, 1), осталось_света=round(k, 4), помеха=round(float(er), 2), глубина_мм=round(Dp1 / frac, 1), акрилата_выжило=round(liv, 2), усадка_проц=round(100 * sh * frac * liv, 3), муть=round(haze, 3), подстройка=fix)
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); N = int(sys.argv[-1]); r = np.random.default_rng(5); lu = lambda a, b: float(np.exp(r.uniform(np.log(a), np.log(b)))); J = []
    J.append(("проверка: идеальный", 10, .1, 100., .02, 1., 0., 1e-9, 0, 0, 1))
    for s in range(N):
        u = dict(Dp1=lu(.15, .6), n1=lu(.005, .02), sh=lu(.03, .07), haze=lu(.005, .2)); l0, l1 = lu(.05, .5), r.uniform(.6, .95)
        for nm, L, f, lv, pl in (("чистая смола, 10 мм", 10, 1., 1., 0), ("пластинка 2 мм, 10%", 2, .1, l0, 1), ("кубик 10 мм, 10%", 10, .1, l0, 0), ("кубик 10 мм, 3%", 10, .03, l0, 0), ("кубик 10 мм, 3%, смола цела", 10, .03, l1, 0), ("пластинка 2 мм, 10%, смола цела", 2, .1, l1, 1)):
            for fx in (0, 1): J.append((nm, L, f, u["Dp1"], u["n1"], lv, u["sh"], u["haze"], fx, pl, s))
    t = time.time(); 
    with ProcessPoolExecutor(8) as ex: R = list(ex.map(one, J))
    print(R[0]); 
    for nm in dict.fromkeys(x["кусок"] for x in R[1:]):
        for fx in (0, 1): q = [x for x in R[1:] if x["кусок"] == nm and x["подстройка"] == fx]; v = np.array([x["верно"] for x in q]); print(f'{nm:34} подстройка {fx}: верно медиана {np.median(v):.2f}, мин {v.min():.2f}, макс {v.max():.2f}, работает (>=0.8) в {(v >= .8).mean():.0%}; сила {np.median([x["сила"] for x in q]):.1f}, света {np.median([x["осталось_света"] for x in q]):.3f}, помеха {np.median([x["помеха"] for x in q]):.2f}')
    print("секунд", round(time.time() - t)); json.dump(R, open("itog_smola.json" if N > 3 else "itog_smola_proba.json", "w", encoding="utf8"), ensure_ascii=False, indent=1)
