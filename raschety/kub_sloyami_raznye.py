"""В КАЖДОМ СЛОЕ СВОЯ КАРТИНКА: 722 засвета поделены на 10 слоёв, каждая строка весов живёт только в своём слое. Если кусок между слоями сдвинулся на d мкм,
полосы нового слоя не совпадают со старыми: каждая решётка получает множитель среднее по слоям exp(i K d). Свет, усадка и муть здесь не считаны."""
import sys, json, numpy as np, torch
from concurrent.futures import ProcessPoolExecutor
from kub_chat2 import *
from kub_smola import dirs, KZ, K0, p, NO
def one(a):
    s, sd = a; torch.set_num_threads(1); torch.manual_seed(sd); r = np.random.default_rng(sd); N = 10
    ix, iy = dirs(-.26 * K0, 38, NI, p * (1 + 1 / 38)); ox, oy = dirs(.26 * K0, 40, NO, p); iz, oz = KZ(ix, iy), KZ(ox, oy); D = r.normal(0, s, (N, 3)); lay = r.permutation(NI) % N; d = D[lay]
    B = np.exp(1j * (np.subtract.outer(ox, ix).T * d[:, :1] + np.subtract.outer(oy, iy).T * d[:, 1:2] + np.subtract.outer(oz, iz).T * d[:, 2:]))
    B = B * np.exp(-1j * np.angle(B.sum(1, keepdims=True))); z = np.load("kub_chat_10.npz"); c = Cube(); c.E.weight.data = torch.tensor(z["E"].astype(np.float32)); c.p.data = torch.tensor(float(z["p"]))
    with torch.no_grad(): W = torch.view_as_complex(torch.tensor(z["P"].astype(np.float32))) * torch.tensor(B.astype(np.complex64)); er = .07 / float(np.sqrt((abs(B) ** 2).mean())); c.W = c.damage(W, 15., .3, er); return s, score(c, tests()["новая формулировка"])[0], round(float((abs(B) ** 2).mean()), 3)
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    with ProcessPoolExecutor(6) as ex: R = list(ex.map(one, [(s, k) for s in (0, .06, .1, .15, .2, .4, 1.) for k in range(4)]))
    O = [dict(sdvig_mkm=s, verno=[x[1] for x in R if x[0] == s], sveta=float(np.mean([x[2] for x in R if x[0] == s]))) for s in dict.fromkeys(x[0] for x in R)]
    for o in O: print(o)
    json.dump(O, open("itog_sloyami_raznye.json", "w", encoding="utf8"), ensure_ascii=False, indent=1)
