"""Мешают ли этажи друг другу. Настоящие волны (двумерное уравнение Гельмгольца, ряд Борна до 4 отражений), кусок 100x100 мкм, 405 нм.
'сбоку': 4 этажа, луч-лист идёт вдоль этажа, ответ уходит вверх; во всех этажах входы под ОДНИМИ углами.
'сверху': 8 слоёв, луч идёт через весь кусок, у каждой строки свой угол и свой слой (как на наброске владельца).
Ошибка = чем ответ полного куска отличается от ответа, где записана только нужная строка и волна рассеялась один раз."""
import sys, json, time, numpy as np
from scipy import fft as sf
from scipy.special import hankel1
from concurrent.futures import ProcessPoolExecutor
lam, n = .405, 1.55; k = 2 * np.pi * n / lam; H = 100.; N = 1440; h = H / N; x = (np.arange(N) + .5) * h - H / 2; X, Z = np.meshgrid(x, x, indexing="ij")
def solver():
    P = 2 * N; q = np.minimum(np.arange(P), P - np.arange(P)) * h; R = np.hypot(q[:, None], q[None]); R[0, 0] = 1; g = .25j * hankel1(0, k * R); a = h / np.pi ** .5; g[0, 0] = (.25j * (2 / (k * a) * hankel1(1, k * a)) - 1 / (np.pi * a * a * k * k)) if False else .25j * (1 + 2j / np.pi * (np.log(k * a / 2) + .5772 - .5))
    F = sf.fft2((g * h * h).astype(np.complex64), workers=2); return lambda s: sf.ifft2(sf.fft2(s.astype(np.complex64), (P, P), workers=2) * F, workers=2)[:N, :N]
def job(a):
    mode, dn, seed = a; r = np.random.default_rng(seed); G = solver(); t0 = time.time(); no = 8
    if mode == "сбоку":
        fl = 4; hh = H / fl; per = 3; angi = np.arange(per) * .045 - .045; ango = np.pi / 2 + (np.arange(no) - no / 2 + .5) * .035; rows = [(f, a_) for f in range(fl) for a_ in angi]
        win = [np.abs(Z - (-H / 2 + (f + .5) * hh)) < hh / 2 for f in range(fl)]
    else:
        fl = 8; hh = H / fl; per = 2; st = .035; ango = .35 + np.arange(no) * st; angi = -.75 + np.arange(fl * per) * st * 1.25 * .82; pr = r.permutation(fl * per); rows = [(j % fl, angi[pr[j]]) for j in range(fl * per)]
        win = [np.abs(Z - (-H / 2 + (f + .5) * hh)) < hh / 2 for f in range(fl)]
    di = (lambda t: (np.cos(t), np.sin(t))) if mode == "сбоку" else (lambda t: (np.sin(t), np.cos(t))); do = di
    pw = lambda t: np.exp(1j * k * (di(t)[0] * X + di(t)[1] * Z)); W = (r.standard_normal((len(rows), no)) + 1j * r.standard_normal((len(rows), no))) / 2 ** .5; O = [pw(t) for t in ango]
    each = []
    for (f, t), w in zip(rows, W): each.append((dn / per ** .5 / no ** .5 * (sum(w[j] * O[j] for j in range(no)) * pw(t).conj()).real * win[f]).astype(np.float32))
    pot = 2 * k * k / n; allv = sum(each) * pot; edge = np.exp(-(x / (H * .38)) ** 6)
    meas = lambda E: np.array([(O[j][:, -3].conj() * E[:, -3] * edge).mean() for j in range(no)]); err, ord1, sil = [], [], []
    for q in r.permutation(len(rows))[:5]:
        f, t = rows[q]; ux, uz = di(t); zc = -H / 2 + (f + .5) * hh; xp = (0, zc); perp = (X - xp[0]) * uz - (Z - xp[1]) * ux
        E0 = pw(t) * np.exp(-(perp / (hh * .4 if mode == "сбоку" else 34.)) ** 4); tgt = meas(G(each[q] * pot * E0)); E, S = E0, 0
        for o in range(4):
            E = G(allv * E); S = S + E
            if o == 0: ord1.append(np.linalg.norm(meas(S) - tgt) / np.linalg.norm(tgt))
        err.append(np.linalg.norm(meas(S) - tgt) / np.linalg.norm(tgt)); sil.append(float(np.abs(E[::4, ::4]).max()))
    return dict(свет=mode, dn=dn, ошибка_проц=round(100 * float(np.sqrt(np.mean(np.square(err)))), 1), чужие_полосы_проц=round(100 * float(np.sqrt(np.mean(np.square(ord1)))), 1), хвост_ряда=round(max(sil), 5), секунд=round(time.time() - t0))
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); J = [(m, d, 1) for m in ("сбоку", "сверху") for d in (.0003, .003)]
    with ProcessPoolExecutor(4) as ex: R = list(ex.map(job, J))
    for q in R: print(q)
    json.dump(R, open("itog_etazhi_volny.json", "w", encoding="utf8"), ensure_ascii=False, indent=1)
