"""Словарь (пространство смысла) тоже в кубе. Вспышка 1: слова -> N точек мысли. Программа берёт логарифм яркости (таблица на 256 чисел), показывает точки
на экране в 8 битах. Вспышка 2: другое место куба, N точек + ровный луч -> окошки слов; программа только ищет самое яркое.
чтение словаря: одно окошко (только яркость) | за и против (яркость двух окошек, разность) | третий луч (видна сама волна со знаком).
Запуск: kub_slovar.py ШАГОВ ПОТОКОВ ПРОЦЕССОВ"""
import json, sys, time, random
from concurrent.futures import ProcessPoolExecutor
import numpy as np, torch
import kub_chat2 as k2
from model_kuba import OUT
V, NI = k2.V, k2.NI
class Kub(k2.Base):
    def __init__(s, kind, N):
        super().__init__(); s.kind, s.M = kind, V * (2 if kind == "за и против" else 1); s.E = torch.nn.Embedding(k2.BK, 2 * k2.D, padding_idx=0); s.P = torch.nn.Parameter(torch.randn(NI, N, 2) * .3)
        s.Q = torch.nn.Parameter(torch.randn(N + 1, s.M, 2) * .3); s.p = torch.nn.Parameter(torch.tensor(1.)); s.err = (15., .3, .1); s.W = None; s.cam = .03; s.ref = 5.
    def damage(s, W, dr, sm, er): W = W * (torch.exp(1j * np.deg2rad(dr) * torch.randn(len(W), 1)) * (1 - sm * torch.rand(len(W), 1))); return W + er * W.detach().abs().square().mean().sqrt() * torch.view_as_complex(torch.randn(*W.shape, 2)) / 2 ** .5
    def forward(s, B, fl):
        W, D = s.W if s.W is not None else (s.damage(torch.view_as_complex(s.P), *s.err), s.damage(torch.view_as_complex(s.Q), *s.err))
        x = torch.cat([torch.view_as_complex(s.code(B).contiguous()).flatten(1), torch.stack([fl, torch.ones_like(fl)], 1) + 0j], 1); n = len(B)
        I = (x @ W).abs().square(); I = I / I.mean(1, keepdim=True); a = torch.log((I + s.cam * torch.randn(I.shape)).clamp_min(0) + .02) / 4
        a = a + ((a * 127).round() / 127 - a).detach(); y = torch.cat([a, torch.ones(n, 1)], 1) + 0j; y = y @ D; y = y / y.abs().square().mean(1, keepdim=True).sqrt()
        if s.kind == "третий луч": return s.p.exp() * ((y * torch.exp(1j * np.deg2rad(s.ref) * torch.randn(n, 1))).real + s.cam * torch.randn(y.shape))
        I = y.abs().square(); I = I + s.cam * torch.randn(I.shape)
        return s.p.exp() * (torch.log(I.clamp_min(0) + .02) if s.kind == "одно окошко" else I[:, :V] - I[:, V:])
def job(a):
    kind, N, seed, steps, th = a; k2.shuffle = True; torch.set_num_threads(th); torch.manual_seed(seed); r = random.Random(seed); t = time.time(); net = Kub(kind, N); X, F, Y = k2.pool(r, 1000 if steps < 100 else 45000)
    opt = torch.optim.Adam(net.parameters(), lr=.004); sch = torch.optim.lr_scheduler.OneCycleLR(opt, .01, total_steps=steps)
    for q in range(steps):
        i = torch.randint(len(Y), (256,)); L = torch.nn.functional.cross_entropy(net(X[i].int(), F[i]), Y[i]); opt.zero_grad(); L.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 5.); opt.step(); sch.step(); assert torch.isfinite(L)
    net.eval(); TS = k2.tests(); NF = TS["новая формулировка"]; o = {"словарь": kind, "точек": N, "зерно": seed, "решёток": NI * N + (N + 1) * net.M, "ошибка учёбы": round(L.item(), 2)}
    with torch.no_grad():
        P, Q = torch.view_as_complex(net.P), torch.view_as_complex(net.Q); net.W = (P, Q); fr = []
        for k_, x in TS.items(): torch.manual_seed(1); o[k_] = k2.score(net, x)[0]
        o["свободная речь вместе"] = round((o["свободные фразы"] * len(TS["свободные фразы"]) + o["свободные фразы 2"] * len(TS["свободные фразы 2"])) / (len(TS["свободные фразы"]) + len(TS["свободные фразы 2"])), 3)
        for nm, e, g in (("ошибка 30% в обоих", (0, 0, .3), 3), ("ошибка 60% только в словаре", (0, 0, .6), 2), ("полосы словаря уплыли на 20°", (20, 0, 0), 2)):
            torch.manual_seed(1); net.W = (net.damage(P, *e) if g & 1 else P, net.damage(Q, *e)); o[nm] = k2.score(net, NF)[0]
        net.W = (P, Q); torch.manual_seed(1); net.cam = .1; o["шум камеры 10%"] = k2.score(net, NF)[0]
    return {**o, "секунд": round(time.time() - t)}
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); st, th, pr = map(int, sys.argv[1:4]); RR = []
    with ProcessPoolExecutor(pr) as ex:
        for r in ex.map(job, [(k, N, s, st, th) for s in ((10,) if st < 100 else (10, 11)) for N in (256, 64) for k in ("одно окошко", "за и против", "третий луч")]): RR.append(r); print(json.dumps(r, ensure_ascii=False), flush=True); st >= 100 and (OUT / "itog_slovar.json").write_text(json.dumps(RR, ensure_ascii=False, indent=1), "utf-8")
