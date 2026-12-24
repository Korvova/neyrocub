"""Сменные пластинки знаний. Куб из kub_zadacha НЕ доучивается. Знание (отношение 'кто -> кто') записано на отдельной пластинке:
только углы поворота (фаза), её просвечивает ровный луч, дальше тот же куб делает шаг. Меняем пластинку - меняется знание."""
import json, random, sys, numpy as np, torch
import kub_zadacha as k
from kub_zadacha import *
sys.stdout.reconfigure(encoding="utf-8"); torch.set_num_threads(6); torch.manual_seed(0); z = np.load("kub_zadacha_0.npz")
c = k.Cube(); c.TH = torch.tensor(z["ugly"].astype(np.float32)); c.A = torch.tensor(z["a"]); c.g = torch.tensor(float(z["g"])); r = random.Random(5)
def plate(m):                                                   # запись: угол = половина фазы нужной волны
    f = torch.zeros(n, n)
    for a, b in m.items(): f[a, b] = 1
    w = torch.einsum("ij,ix,jy->yx", f + 0j, WHO, TO); return torch.angle(w) / 2, w.abs().square().mean().sqrt()
def step(pl, at, deg=0., sh=0):
    th, amp = pl; th = th + np.deg2rad(deg) * torch.randn(M, M)
    if sh: th = torch.roll(th, (r.choice((-sh, sh)), r.choice((-sh, sh))), (0, 1))
    u = c.A[3].exp() * amp * torch.exp(2j * th)[None] + c.A[4].exp() * torch.einsum("bx,y->byx", WHO[at], NOTE); return c.fly(u, 1, 2.)[:, 18:].argmax(1)
o = {}
with torch.no_grad():
    R = [{a: (r.choice([b for b in range(n) if b != a]) if r.random() < .85 else 8) for a in range(n)} for _ in range(60)]; PL_ = [plate({a: b for a, b in m.items() if b < 8}) for m in R]; at = torch.arange(n)
    for name, kw in (("точная пластинка", {}), ("пластинка с ошибкой 5°", dict(deg=5.)), ("пластинка с ошибкой 15°", dict(deg=15.)), ("пластинка вставлена криво на 1 точку", dict(sh=1)), ("криво на 5 точек", dict(sh=5))):
        o["один шаг, " + name] = round(float(np.mean([(step(p, at, **kw) == torch.tensor([m[a] for a in range(n)])).float().mean() for p, m in zip(PL_, R)])), 3)
    for L in (2, 3, 5):                                         # цепочка из L РАЗНЫХ пластинок подряд: 'друг соседа начальника Маши'
        ok = []
        for _ in range(200):
            I = r.sample(range(60), L); a = b = r.randrange(n)
            for i in I:
                if b < 8: b = R[i][b]
                if a < 8: a = step(PL_[i], torch.tensor([a])).item()
            ok.append(a == b)
        o[f"цепочка из {L} разных пластинок"] = round(float(np.mean(ok)), 3)
print(json.dumps(o, ensure_ascii=False, indent=1)); open(OUT / "itog_plastinki.json", "w", encoding="utf-8").write(json.dumps(o, ensure_ascii=False, indent=1))
