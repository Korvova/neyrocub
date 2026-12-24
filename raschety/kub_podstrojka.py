"""Идея владельца: камера сама строит "пространство смысла" под готовый куб. Куб на 64 точки записан с ошибками; решётки больше не меняются.
Показываем ему уроки, камера видит точки, программа заново подбирает только таблицу слов. Испорченный куб до и после такой подстройки.
Запуск: kub_podstrojka.py ШАГОВ ПОТОКОВ"""
import json, sys, time, random
from concurrent.futures import ProcessPoolExecutor
import numpy as np, torch
import kub_chat2 as k2
from kub_koordinaty import Kub
from model_kuba import OUT
BAD = {"без порчи": (0, 0, 0), "ошибка решёток 60%": (0, 0, .6), "ошибка решёток 100%": (0, 0, 1.), "полосы уплыли на 45°": (45, 0, 0), "полосы уплыли как попало": (1000, 0, 0)}
def fit(net, X, F, Y, par, lr, steps):
    opt = torch.optim.Adam(par, lr=lr); sch = torch.optim.lr_scheduler.OneCycleLR(opt, 2.5 * lr, total_steps=steps)
    for _ in range(steps):
        i = torch.randint(len(Y), (256,)); L = torch.nn.functional.cross_entropy(net(X[i].int(), F[i]), Y[i]); opt.zero_grad(); L.backward(); torch.nn.utils.clip_grad_norm_(par, 5.); opt.step(); sch.step()
def job(a):
    seed, steps, th = a; k2.shuffle = True; torch.set_num_threads(th); torch.manual_seed(seed); net = Kub(64); X, F, Y = k2.pool(random.Random(seed), 1000 if steps < 100 else 45000); fit(net, X, F, Y, list(net.parameters()), .004, steps)
    TS = k2.tests(); W0 = torch.view_as_complex(net.P).detach(); T0, b0 = net.T.detach().clone(), net.b.detach().clone(); o = {"зерно": seed}
    def ex():
        with torch.no_grad(): torch.manual_seed(1); return {k_: k2.score(net, TS[k_])[0] for k_ in ("новая формулировка", "новая пара зверей")}
    for p in (net.E.weight, net.P): p.requires_grad_(False)
    for nm, e in BAD.items():
        torch.manual_seed(7); net.W = net.damage(W0, *e); net.T.data, net.b.data = T0.clone(), b0.clone(); r = {"до": ex()}; t = time.time(); fit(net, X, F, Y, [net.T, net.b], .01, max(3, steps * 3 // 10)); r["секунд на подстройку"] = round(time.time() - t); r["после"] = ex(); o[nm] = r
    return o
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); st, th = map(int, sys.argv[1:3])
    with ProcessPoolExecutor(2) as ex: RR = list(ex.map(job, [(s, st, th) for s in (10, 11)]))
    for r in RR: print(json.dumps(r, ensure_ascii=False, indent=0).replace("\n", " "))
    if st >= 100: (OUT / "itog_podstrojka.json").write_text(json.dumps(RR, ensure_ascii=False, indent=1), "utf-8")
