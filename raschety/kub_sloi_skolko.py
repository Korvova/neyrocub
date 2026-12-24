"""Куб из чистой смолы, слои под стеклом: 1) какой толщины слой переживает усадку (чат-куб); 2) сколько весов влезет в 1 и 5 см.
Пределы: сила записи против мути (как в kub_smola) и место: разных направлений решёток не больше, чем позволяет ширина куба (на решётку 3 ширины луча по каждой оси)."""
import sys, json, numpy as np, torch
from concurrent.futures import ProcessPoolExecutor
import kub_smola as k
from kub_chat2 import *
def one(a):
    T, s, sd = a; torch.set_num_threads(1); torch.manual_seed(sd); np.random.seed(sd); B, _ = k.A(float(T), 1e9, s, 1, 1, F=.02); q = float((abs(B) ** 2).mean())
    z = np.load("kub_chat_10.npz"); c = Cube(); c.E.weight.data = torch.tensor(z["E"].astype(np.float32)); c.p.data = torch.tensor(float(z["p"]))
    with torch.no_grad(): W = torch.view_as_complex(torch.tensor(z["P"].astype(np.float32))) * torch.tensor(B.astype(np.complex64)); c.W = c.damage(W, 15., .3, .07 / q ** .5); return T, s, score(c, tests()["новая формулировка"])[0], round(q, 2)
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    with ProcessPoolExecutor(8) as ex: R = list(ex.map(one, [(T, s, 1) for T in (1000, 300, 100, 50) for s in (.03, .06)]))
    for x in R: print("слой мкм, усадка, верно, света:", x)
    r = np.random.default_rng(3); m = 40000; lu = lambda a, b: np.exp(r.uniform(np.log(a), np.log(b), m)); n1, h = lu(.0002, .003), lu(.005, .2); O = {}
    for D in (1, 5):
        M = np.pi * n1 * D * 1e4 / .405; ras = (1 - (1 - h) ** D) * (.405 / 19) * (.405 / 14) / 1.55 ** 2 / (4 * np.pi) * 1.5; Wm = .06 * M / np.sqrt(ras / 2) * 150e3
        K0 = 2 * np.pi * 1.55 / .405; mesto = (.8 * K0 / (3 * 2 * np.pi / (D * 1e4))) ** 2; W = np.minimum(Wm, mesto) / 1e6
        O[D] = dict(po_sile_mln=np.percentile(Wm / 1e6, [10, 50, 90]).round().tolist(), po_mestu_mln=round(mesto / 1e6), itog_mln=np.percentile(W, [10, 50, 90]).round().tolist()); print(D, "см", O[D])
    json.dump(dict(sloj=R, kub=O), open("itog_sloi_skolko.json", "w", encoding="utf8"), ensure_ascii=False, indent=1)
