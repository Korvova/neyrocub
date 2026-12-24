"""Идея владельца: окошек по одному на слово нет. Куб зажигает N точек, их яркости - координаты в "пространстве смысла",
а крошечная программа (под ESP32) находит в таблице слово, которое ближе всего к этому месту. Таблица слов учится вместе с кубом, потом округляется до 8 бит.
Запуск: kub_koordinaty.py ШАГОВ ПОТОКОВ ПРОЦЕССОВ"""
import json, sys, time, random
from concurrent.futures import ProcessPoolExecutor
import numpy as np, torch
import kub_chat2 as k2
from model_kuba import OUT
V, NI = k2.V, k2.NI
class Kub(k2.Base):
    def __init__(s, N):
        super().__init__(); s.E = torch.nn.Embedding(k2.BK, 2 * k2.D, padding_idx=0); s.P = torch.nn.Parameter(torch.randn(NI, N, 2) * .3)
        s.T = torch.nn.Parameter(torch.randn(V, N) * (3 / N ** .5)); s.b = torch.nn.Parameter(torch.zeros(V)); s.err = (15., .3, .1); s.W = None; s.cam = .03
    damage = k2.Cube.damage
    def forward(s, B, fl):
        x = torch.cat([torch.view_as_complex(s.code(B).contiguous()).flatten(1), torch.stack([fl, torch.ones_like(fl)], 1) + 0j], 1)
        I = (x @ (s.W if s.W is not None else s.damage(torch.view_as_complex(s.P), *s.err))).abs().square(); I = I / I.mean(1, keepdim=True)
        return torch.log((I + s.cam * torch.randn(I.shape)).clamp_min(0) + .02) @ s.T.T + s.b
def job(a):
    N, seed, steps, th = a; k2.shuffle = True; torch.set_num_threads(th); torch.manual_seed(seed); r = random.Random(seed); t = time.time(); net = Kub(N); X, F, Y = k2.pool(r, 1000 if steps < 100 else 45000)
    opt = torch.optim.Adam(net.parameters(), lr=.004); sch = torch.optim.lr_scheduler.OneCycleLR(opt, .01, total_steps=steps)
    for q in range(steps):
        i = torch.randint(len(Y), (256,)); L = torch.nn.functional.cross_entropy(net(X[i].int(), F[i]), Y[i]); opt.zero_grad(); L.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 5.); opt.step(); sch.step(); assert torch.isfinite(L)
    net.eval(); TS = k2.tests(); o = {"точек": N, "зерно": seed, "решёток": NI * N, "чисел в таблице": V * N}
    with torch.no_grad():
        W0 = torch.view_as_complex(net.P); net.W = W0; m = net.T.abs().max() / 127; net.T.data = (net.T / m).round() * m      # таблица в 8 битах
        for k_, x in TS.items(): torch.manual_seed(1); o[k_] = k2.score(net, x)[0]
        N_ = TS["новая формулировка"]; torch.manual_seed(1); net.W = net.damage(W0, 0, 0, .3); o["ошибка решёток 30%"] = k2.score(net, N_)[0]; net.W = W0; torch.manual_seed(1); net.cam = .1; o["шум камеры 10%"] = k2.score(net, N_)[0]
    return {**o, "секунд": round(time.time() - t)}
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); st, th, pr = map(int, sys.argv[1:4]); RR = []
    with ProcessPoolExecutor(pr) as ex:
        for r in ex.map(job, [(N, s, st, th) for s in ((10,) if st < 100 else (10, 11)) for N in (256, 64, 16, 4)]): RR.append(r); print(json.dumps(r, ensure_ascii=False), flush=True); st >= 100 and (OUT / "itog_koordinaty.json").write_text(json.dumps(RR, ensure_ascii=False, indent=1), "utf-8")
