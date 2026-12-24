"""Матрёшка поправок. Куб 1 пишет веса W с постоянной ошибкой (муть, путаница, неровная запись). Камера измеряет, что вышло; куб 2 пишет только остаток W - вышло
во всю силу смолы, при чтении его вклад умножают на малое число, вместе с ним уменьшается и его ошибка; и так далее. Ошибка e -> e^2 -> e^3...
Мешают: шум измерения (из), и то, что кубы потом уплывают по фазе (дрейф, градусы, у каждого луча свой). Экзамен: чат-куб 11, новые формулировки."""
import json, sys
import numpy as np, torch
import kub_chat2 as k2
from concurrent.futures import ProcessPoolExecutor
def job(a):
    e, iz, dr = a; torch.set_num_threads(2); z = np.load("kub_chat_11.npz"); net = k2.Cube(); net.E.weight.data = torch.tensor(z["E"].astype(np.float32)); net.p.data = torch.tensor(float(z["p"])); W = torch.view_as_complex(torch.tensor(z["P"].astype(np.float32)).contiguous())
    net.eval(); X = k2.tests()["новая формулировка"]; torch.manual_seed(3); rms = lambda A: A.abs().square().mean().sqrt(); cn = lambda: torch.view_as_complex(torch.randn(*W.shape, 2)) / 2 ** .5
    S, T, o = torch.zeros_like(W), torch.zeros_like(W), []                      # S - что измеряет камера сразу после записи, T - что читается потом, после дрейфа
    with torch.no_grad():
        for k in range(1, 7):
            R = W - (S + iz * rms(S) * cn() if k > 1 else 0); C = R + e * rms(R) * cn(); S = S + C; T = T + C * torch.exp(1j * np.deg2rad(dr) * torch.randn(len(W), 1)); net.W = T; torch.manual_seed(1); acc = k2.score(net, X)[0]; torch.manual_seed(100 + k); o.append((k, round(100 * float(rms(T - W) / rms(W)), 1), round(100 * acc)))
    return e, iz, dr, o
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    with ProcessPoolExecutor(5) as ex: R = list(ex.map(job, [(e, iz, dr) for e in (.4, .7, 1.2) for iz, dr in ((0, 0), (.02, 0), (.02, 3))]))
    for e, iz, dr, o in R: print(f"ошибка одного куба {e:.0%}, измерение {iz:.0%}, дрейф {dr}°: (кубов, ошибка %, верно из 100)", o)
    # объём для DeepSeek Flash: ошибка одного набора e(V)=c/sqrt(V); k наборов по V/k дают e^k
    from kub_deepseek import err
    out = {}
    for nm, M in (("рекордная 42", 42), ("хорошая 20", 20), ("средняя 10", 10), ("домашняя 2", 2)):
        c = err(1000, M, .01)[0] * 1000 ** .5; f = lambda k, t: k * (c / t ** (1 / k)) ** 2; out[nm] = {f"цель {t:.0%}": {"один куб, см3": round(f(1, t)), "лучше": min((round(f(k, t)), k) for k in range(1, 9))} for t in (.05, .03)}; print(nm, out[nm])
    open("itog_popravki.json", "w", encoding="utf-8").write(json.dumps({"чат": R, "объём": out}, ensure_ascii=False, indent=1))
