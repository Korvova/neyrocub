"""Куб 10 мм растят слоями по 1 мм, в каждый слой заново пишут те же 722 засвета. Если кусок между слоями сдвинулся на d мкм,
полосы нового слоя не совпадают со старыми: каждая решётка получает множитель среднее по слоям exp(i K d). Свет, усадка и муть здесь не считаны."""
import sys, json, numpy as np, torch
from concurrent.futures import ProcessPoolExecutor
from kub_chat2 import *
from kub_smola import dirs, KZ, K0, p, NO
def one(a):
    os_, s, sd = a; torch.set_num_threads(1); torch.manual_seed(sd); r = np.random.default_rng(sd); N = 10
    ix, iy = dirs(-.26 * K0, 38, NI, p * (1 + 1 / 38)); ox, oy = dirs(.26 * K0, 40, NO, p); iz, oz = KZ(ix, iy), KZ(ox, oy); D = r.normal(0, s, (N, 3)) * np.array([os_ == 'вбок', os_ == 'вбок', os_ == 'вверх']); B = 0
    for d in D: B = B + np.exp(1j * (np.subtract.outer(ox, ix).T * d[0] + np.subtract.outer(oy, iy).T * d[1] + np.subtract.outer(oz, iz).T * d[2])) / N
    B = B * np.exp(-1j * np.angle(B.sum(1, keepdims=True))); z = np.load("kub_chat_10.npz"); c = Cube(); c.E.weight.data = torch.tensor(z["E"].astype(np.float32)); c.p.data = torch.tensor(float(z["p"]))
    with torch.no_grad(): W = torch.view_as_complex(torch.tensor(z["P"].astype(np.float32))) * torch.tensor(B.astype(np.complex64)); er = .07 / float(np.sqrt((abs(B) ** 2).mean())); c.W = c.damage(W, 15., .3, er); return (os_, s), score(c, tests()["новая формулировка"])[0], round(float((abs(B) ** 2).mean()), 3)
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    with ProcessPoolExecutor(6) as ex: R = list(ex.map(one, [(o, s, k) for o, v in (('вбок', (.03, .06, .1)), ('вверх', (.1, .2, .4, .8, 2., 20.))) for s in v for k in range(4)]))
    O = [dict(sdvig_mkm=s, verno=[x[1] for x in R if x[0] == s], sveta=float(np.mean([x[2] for x in R if x[0] == s]))) for s in dict.fromkeys(x[0] for x in R)]
    for o in O: print(o)
    json.dump(O, open("itog_sloyami_osi.json", "w", encoding="utf8"), ensure_ascii=False, indent=1)
