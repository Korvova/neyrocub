"""Что даёт чат-кубу чтение фазы камерой (третий луч мимо куба). Уроки, вход и экзамен те же, что в kub_chat2; меняется только чтение окошек.
яркость R       : R пятен на слово, оценка слова = логарифм суммы яркостей (как в chat.html).
плюс-минус R    : тоже одна яркость, но половина пятен идёт с минусом (проверка: вдруг дело в минусах, а не в фазе).
фаза R          : пятно даёт два числа (две составляющие волны). Оценка слова = первое число + остальные в квадрате, поочерёдно с плюсом и минусом.
                  R = 0.5: одно пятно на два слова. Подгоняемых чисел в программе нет, весь ум в решётках.
Запуск: kub_faza.py ШАГОВ ПОТОКОВ ПРОЦЕССОВ"""
import json, sys, time, random
from concurrent.futures import ProcessPoolExecutor
import numpy as np, torch
import kub_chat2 as k2
from model_kuba import OUT
V, NI = k2.V, k2.NI
class Kub(k2.Base):
    def __init__(s, kind, R):
        super().__init__(); s.kind, s.R, s.M = kind, R, int(np.ceil(V * R)); s.E = torch.nn.Embedding(k2.BK, 2 * k2.D, padding_idx=0)
        s.P = torch.nn.Parameter(torch.randn(NI, s.M, 2) * .3); s.p = torch.nn.Parameter(torch.tensor(1.)); s.err = (15., .3, .1); s.W = None; s.ref = 5.; s.cam = .03
    damage = k2.Cube.damage
    def forward(s, B, fl):
        x = torch.cat([torch.view_as_complex(s.code(B).contiguous()).flatten(1), torch.stack([fl, torch.ones_like(fl)], 1) + 0j], 1)
        y = x @ (s.W if s.W is not None else s.damage(torch.view_as_complex(s.P), *s.err)); y = y / y.abs().square().mean(1, keepdim=True).sqrt(); n = len(B)
        if s.kind == "фаза":           # опорный луч мог уплыть: общий поворот фазы; камера шумит в каждом числе
            v = torch.view_as_real(y * torch.exp(1j * np.deg2rad(s.ref) * torch.randn(n, 1))); v = (v + s.cam * torch.randn(v.shape)).flatten(1)[:, :int(V * 2 * s.R)].view(n, V, -1) if s.R >= 1 else (v + s.cam * torch.randn(v.shape)).flatten(1)[:, :V, None]
            sg = torch.tensor([1. if k % 2 == 0 else -1. for k in range(v.shape[2] - 1)]); return s.p.exp() * (v[:, :, 0] + (v[:, :, 1:].square() * sg).sum(2))
        I = y.abs().square(); I = (I + s.cam * torch.randn(I.shape)).view(n, V, s.R)
        if s.kind == "яркость": return s.p.exp() * torch.log((I.sum(2) / s.R).clamp_min(0) + .02)
        h = s.R // 2; return s.p.exp() * (I[:, :, :h].sum(2) - I[:, :, h:].sum(2))
def job(a):
    kind, R, seed, steps, th = a; k2.shuffle = True; torch.set_num_threads(th); torch.manual_seed(seed); r = random.Random(seed); t = time.time(); net = Kub(kind, R); X, F, Y = k2.pool(r, 1000 if steps < 100 else 45000)
    opt = torch.optim.Adam(net.parameters(), lr=.004); sch = torch.optim.lr_scheduler.OneCycleLR(opt, .01, total_steps=steps)
    for q in range(steps):
        i = torch.randint(len(Y), (256,)); L = torch.nn.functional.cross_entropy(net(X[i].int(), F[i]), Y[i]); opt.zero_grad(); L.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 5.); opt.step(); sch.step(); assert torch.isfinite(L)
        if (q + 1) % max(1, steps // 4) == 0: print(f"{kind} {R} {seed}: {100 * (q + 1) // steps}%, {time.time() - t:.0f} с, ошибка {L.item():.2f}", flush=True)
    net.eval(); TS = k2.tests(); o = {"чтение": kind, "пятен на слово": R, "зерно": seed, "решёток": NI * net.M}
    with torch.no_grad():
        W0 = torch.view_as_complex(net.P); net.W = W0
        for k_, x in TS.items(): torch.manual_seed(1); o[k_] = k2.score(net, x)[0]
        N = TS["новая формулировка"]
        for nm, e in (("ошибка решёток 30%", (0, 0, .3)), ("ошибка решёток 60%", (0, 0, .6)), ("полосы уплыли на 20°", (20, 0, 0))): torch.manual_seed(1); net.W = net.damage(W0, *e); o[nm] = k2.score(net, N)[0]
        net.W = W0
        for c in (.1, .3): torch.manual_seed(1); net.cam = c; o[f"шум камеры {c:.0%}"] = k2.score(net, N)[0]
        net.cam = .03
        if kind == "фаза":
            for d in (20., 45.): torch.manual_seed(1); net.ref = d; o[f"третий луч гуляет {d:.0f}°"] = k2.score(net, N)[0]
    return {**o, "секунд": round(time.time() - t)}
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); st, th, pr = map(int, sys.argv[1:4]); C = [("яркость", 4), ("фаза", 4), ("плюс-минус", 4), ("яркость", 2), ("фаза", 2), ("плюс-минус", 2), ("яркость", 1), ("фаза", 1), ("фаза", .5)]
    J = [(k, R, s, st, th) for s in ((10,) if st < 100 else (10, 11)) for k, R in C]; RR = []
    with ProcessPoolExecutor(pr) as ex:
        for r in ex.map(job, J): RR.append(r); print(json.dumps(r, ensure_ascii=False), flush=True); st >= 100 and (OUT / "itog_faza.json").write_text(json.dumps(RR, ensure_ascii=False, indent=1), "utf-8")
