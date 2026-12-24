"""Объёмная голограмма как обучаемый куб. Одна решётка связывает входной луч i с выходным лучом j: сила решётки и сдвиг её полос (фаза) = один вес.
Один засвет = входной луч i + сразу весь узор его выходных лучей. Засветов столько, сколько входных лучей. Учим силы и фазы решёток, камера видит квадрат.
Вход: слово на месте p = свой луч; 'кто->кому' = свой луч; блокнот и режим = свои лучи. Выход: 27 окошек по R лучей.
НЕ учтено: совпадение решёток у разных пар лучей (вырождение Брэгга), усадка и поглощение смолы, перерассеяние."""
import json, sys, time, random
from concurrent.futures import ProcessPoolExecutor
import numpy as np, torch
import kub_sdvig as sd
from kub_sdvig import *
NW = len(WORDS) + 1; NI = NW * WP + 64 + 8 + 2
class Holo(k.Cube):
    def __init__(s, R, only): s.R, s.only, s.fix, s.er = R, only, None, 0.; s.P = (torch.randn(NI, K * R, 2) * .3).requires_grad_(); s.A = torch.zeros(4).requires_grad_(); s.g = torch.tensor(0.).requires_grad_(); s.W = None
    def shifts(s, g): return [0]
    def w(s): return torch.exp(1j * s.P[..., 0] * 4) if s.only else torch.view_as_complex(s.P)
    def go(s, x, cam=.03):
        W = s.w() if s.W is None else s.W; I = ((x + 0j) @ W).abs().square().view(len(x), K, s.R).sum(2); I = I / I.mean(1, keepdim=True); return (I + cam * torch.randn(I.shape)) * s.g.exp()
    def read(s, S, deg=0.):
        x = torch.zeros(len(S), NI); e = enc(S); on = (e < NW - 1).float() * s.A[0].exp(); x = x.scatter(1, e + torch.arange(WP) * NW, on); x[:, -2] = s.A[1].exp(); z = s.go(x); return z[:, :8], z[:, 8:18]
    def step(s, f, at, deg=0.): x = torch.cat([torch.zeros(len(f), NW * WP), f.flatten(1) * s.A[2].exp(), torch.nn.functional.one_hot(at, 8) * s.A[3].exp(), torch.zeros(len(f), 1), torch.ones(len(f), 1)], 1); return s.go(x)[:, 18:]
def job4(a):
    R, only, seed, steps = a; torch.set_num_threads(1); torch.manual_seed(seed); random.seed(seed); r = random.Random(seed); t = time.time(); c = Holo(R, only)
    opt = torch.optim.Adam([{"params": [c.P], "lr": .01}, {"params": [c.A, c.g], "lr": .02}]); sch = torch.optim.lr_scheduler.OneCycleLR(opt, [.02, .03], total_steps=steps)
    for q in range(steps): L = loss(c, r); opt.zero_grad(); L.backward(); opt.step(); sch.step(); assert torch.isfinite(L)
    o = {"учим": "только фазу" if only else "силу и фазу", "лучей на окошко": R, "зерно": seed, "засветов": NI, "решёток": NI * K * R, "ошибка": round(L.item(), 3)}; H = sorted(HID)
    with torch.no_grad():
        W0 = c.w()
        for name, er, dr in (("чисто", 0, 0), ("ошибка решёток 10%", .1, 0), ("ошибка решёток 30%", .3, 0), ("стол уплыл на 20°", 0, 20), ("стол уплыл на 45°", 0, 45)):   # уплыл: у каждого засвета свой случайный сдвиг полос
            torch.manual_seed(5); rm = W0.abs().square().mean().sqrt(); c.W = (W0 + er * rm * torch.view_as_complex(torch.randn(*W0.shape, 2)) / 2 ** .5) * torch.exp(1j * np.deg2rad(dr) * torch.randn(NI, 1)); ok = []
            for i in range(0, len(H), 64): A, B = c.read([fill(THROW[j], x, y) for j, x, y in H[i:i + 64]]); ok += [(p, q) == (x, y) for p, q, (_, x, y) in zip(A.argmax(1).tolist(), B.argmax(1).tolist(), H[i:i + 64])]
            o[name] = {"чтение": round(float(np.mean(ok)), 3), "задачи": exam(c, 200, random.Random(77))}
    return {**o, "секунд": round(time.time() - t)}
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); st = int(sys.argv[1])
    with ProcessPoolExecutor(8) as ex: RR = list(ex.map(job4, [(R, o, s, st) for o in (False, True) for R in (2, 8) for s in (0, 1)]))
    for r in RR: print(json.dumps(r, ensure_ascii=False))
    (OUT / "itog_reshetki.json").write_text(json.dumps(RR, ensure_ascii=False, indent=1), "utf-8")
