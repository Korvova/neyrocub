"""Дрожащий стол для куба из решёток (kub_reshetki, 8 лучей на окошко, сила+фаза).
1) прививка: при учёбе у каждого засвета случайный сдвиг полос; 2) поправка: куб записан с ЛЮБЫМИ сдвигами, их измерили с ошибкой,
и экран даёт каждому входному лучу обратную фазу; 3) смаз: стол дрожал ВО ВРЕМЯ засвета, контраст всей записи этого луча упал случайно."""
import json, sys, time, random
from concurrent.futures import ProcessPoolExecutor
import numpy as np, torch
from kub_reshetki import *
rot = lambda d: torch.exp(1j * np.deg2rad(d) * torch.randn(NI, 1)); anyph = lambda: torch.exp(2j * np.pi * torch.rand(NI, 1))
def job5(a):
    tr, sm, seed, steps = a; torch.set_num_threads(1); torch.manual_seed(seed); random.seed(seed); r = random.Random(seed); t = time.time(); c = Holo(8, False)
    opt = torch.optim.Adam([{"params": [c.P], "lr": .01}, {"params": [c.A, c.g], "lr": .02}]); sch = torch.optim.lr_scheduler.OneCycleLR(opt, [.02, .03], total_steps=steps)
    for q in range(steps):
        d = tr * min(1, q / (steps * .3)); c.W = c.w() * rot(d) * (1 - sm * torch.rand(NI, 1)); L = loss(c, r); opt.zero_grad(); L.backward(); opt.step(); sch.step(); assert torch.isfinite(L)
    o = {"трясли при учёбе": f"{tr}°" + (f", смаз до {int(sm * 100)}%" if sm else ""), "зерно": seed}; H = sorted(HID)
    with torch.no_grad():
        W0 = c.w(); T = {f"уплыл {d}°": (lambda d=d: rot(d)) for d in (0, 20, 45, 90)}; T["уплыл как угодно"] = anyph
        for e in (5, 10, 20): T[f"как угодно + поправка с ошибкой {e}°"] = lambda e=e: rot(e)            # сдвиг и обратная фаза экрана сокращаются, остаётся ошибка измерения
        T["смаз до 50%"] = lambda: 1 - .5 * torch.rand(NI, 1) + 0j; T["смаз до 80%"] = lambda: 1 - .8 * torch.rand(NI, 1) + 0j; T["смаз до 50% + поправка 10°"] = lambda: (1 - .5 * torch.rand(NI, 1)) * rot(10)
        for name, f in T.items():
            v = []
            for q in range(4): torch.manual_seed(50 + q); c.W = W0 * f(); v.append(exam(c, 50, random.Random(77 + q)))      # 4 разных записи
            o[name] = round(float(np.mean(v)), 3)
    return {**o, "секунд": round(time.time() - t)}
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); st = int(sys.argv[1])
    with ProcessPoolExecutor(10) as ex: RR = list(ex.map(job5, [(tr, sm, s, st) for tr, sm in ((0, 0), (20, 0), (45, 0), (90, 0), (20, .5)) for s in (0, 1)]))
    for r in RR: print(json.dumps(r, ensure_ascii=False))
    (OUT / "itog_drozhit.json").write_text(json.dumps(RR, ensure_ascii=False, indent=1), "utf-8")
