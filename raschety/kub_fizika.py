"""Уживутся ли решётки чат-куба в одном куске? Толстая голограмма, слабые решётки (первое приближение Борна).
Решётка (i,j) = k_j - k_i. Когда светит луч i2, она отправляет свет в k_j + (k_i2 - k_i): сила = попадание в чужое окошко (поперёк) x рассогласование Брэгга (вдоль).
Зелёный 532 нм, n=1.5, входные лучи вокруг -15°, выходные вокруг +15° внутри куска. Луч гауссов, радиус = половина стороны куска.
Раскладка 'сетка в сетку': шаг углов у входа и выхода одинаков. 'нониус': шаг входа чуть больше (как у штангенциркуля), чужие лучи падают мимо окошек.
НЕ учтено: усадка, повторное рассеяние, поглощение, неровный засвет."""
import json, sys, time, numpy as np, torch
from concurrent.futures import ProcessPoolExecutor
import kub_chat as kc
from kub_chat import *
K0 = 2 * np.pi * 1.5 / .532; GX, GY = 40, 38; IX, IY = 38, 19; p = .01 * K0       # шаг направлений 0.01 рад
def dirs(cx, nx, ny, px, py): x = np.tile((np.arange(nx) - nx / 2) * px, ny) + cx; y = np.repeat((np.arange(ny) - ny / 2) * py, nx); return torch.tensor(np.stack([x, y, np.sqrt(K0 ** 2 - x ** 2 - y ** 2)], 1))
def crosstalk(W, L, vern):     # L, мкм -> матрица, которую реально видит камера
    ki = dirs(-.26 * K0, IX, IY, p * (1 + vern / IX), p * (1 + vern / IY))[:NI]; O_ = V * R_; ko = dirs(.26 * K0, GX, GY, p, p); jx, jy = torch.arange(O_) % GX, torch.arange(O_) // GX; out = torch.zeros_like(W); w = L / 2
    full = torch.zeros(NI, GX * GY, dtype=W.dtype); full[:, :O_] = W
    for a in range(NI):
        s = ki[a] - ki; sx, sy = torch.round(s[:, 0] / p), torch.round(s[:, 1] / p); g = torch.exp(-(((s[:, 0] - sx * p) ** 2 + (s[:, 1] - sy * p) ** 2) * w ** 2) / 4); use = torch.nonzero(g > 1e-3)[:, 0]
        qx, qy = jx[None] - sx[use, None].long(), jy[None] - sy[use, None].long(); ok = (qx >= 0) & (qx < GX) & (qy >= 0) & (qy < GY); q = (qy.clamp(0, GY - 1) * GX + qx.clamp(0, GX - 1))   # откуда (j) свет пришёл в окошко o
        dz = ko[:O_, 2][None] - (ki[a, 2] + ko[q, 2] - ki[use, 2][:, None]); out[a] = (full[use].gather(1, q) * ok * g[use, None] * torch.sinc(dz * L / 2 / np.pi)).sum(0).to(W.dtype)
    return out
def one(a):
    kind, L, vern, er = a; torch.set_num_threads(2); torch.manual_seed(3); z = np.load("kub_chat_0.npz"); c = Cube(); c.P.data = torch.tensor(z["P"].astype(np.float32)); c.E.weight.data = torch.tensor(z["E"].astype(np.float32)); c.p.data = torch.tensor(float(z["p"])); t = time.time()
    with torch.no_grad():
        W = torch.view_as_complex(c.P); o = {"проверка": kind}
        if L: w2 = crosstalk(W, L * 1000., vern); o["чужого света, доля от своего"] = round(((w2 - W).abs().square().mean() / W.abs().square().mean()).item(), 4); W = w2
        c.W = c.damage(W, 0, 0, er) if er else W; TS = tests(); o["новая формулировка"], o["новая пара зверей"] = score(c, TS["новая формулировка"])[0], score(c, TS["новая пара зверей"])[0]
    return {**o, "секунд": round(time.time() - t)}
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); J = [("без физики", 0, 0, 0)] + [(f"сетка в сетку, кусок {L} мм", L, 0, 0) for L in (1, 5, 10)] + [(f"нониус, кусок {L} мм", L, 1, 0) for L in (.5, 1, 2, 3, 5)] + [(f"рассеянный свет = {int(100 * e * e)}% от полезного", 0, 0, e) for e in (.5, .707, 1., 1.415, 2.)]
    with ProcessPoolExecutor(5) as ex: R = list(ex.map(one, J))
    for r in R: print(r)
    (OUT / "itog_fizika.json").write_text(json.dumps(R, ensure_ascii=False, indent=1), "utf-8")
    for Mn in (1, 5, 20):                                        # M/# - сила материала; сила одной записи (M#/N)^2
        eta = (Mn / NI) ** 2; ph = .01 * .01 / (6.626e-34 * 3e8 / 532e-9); print(f"сила смолы M#={Mn}: в полезный свет уходит {eta:.1e}, на одно пятно {eta / (V * R_):.1e} от лазера; фотонов на пятно за 0,01 с при 10 мВт: {ph * eta / (V * R_):.1e}")
