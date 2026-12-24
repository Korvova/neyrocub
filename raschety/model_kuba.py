"""Прозрачный куб: 8 фазовых пластинок внутри смолы, лазер 0,65 мкм, вопрос подан R раз.
Волна считается честно (угловой спектр). Порога и усилителя внутри НЕТ.
Задачи: рукописные цифры и "чётно ли число огоньков из 6" (без нелинейности не решается)."""
import json, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np, torch
OUT = Path(__file__).parent
M, PX, LAM, GAP, PL = 64, 25e-6, .65e-6 / 1.5, 25e-3, 8   # сетка, точка 25 мкм, волна в смоле, шаг 25 мм, пластинок
f = torch.fft.fftfreq(M, PX); F2 = f[:, None] ** 2 + f[None] ** 2
PROP = torch.exp(-1j * np.pi * LAM * GAP * F2).to(torch.complex64)
r = torch.arange(M) - M / 2 + .5; EDGE = torch.exp(-((r.abs() / 30) ** 16)); EDGE = EDGE[:, None] * EDGE[None]  # края поглощают

def digits(train):
    from sklearn.datasets import load_digits
    d = load_digits(); s = slice(0, 1200) if train else slice(1200, None)
    x = torch.tensor(d.images[s] / 16, dtype=torch.float32)
    return x.repeat_interleave(5, 1).repeat_interleave(5, 2), torch.tensor(d.target[s])

def parity():
    b = torch.tensor([[(i >> k) & 1 for k in range(6)] for i in range(64)])
    x = b.float().reshape(64, 2, 3).repeat_interleave(20, 1).repeat_interleave(13, 2)
    return torch.nn.functional.pad(x, (0, 1)), b.sum(1) % 2

def put(x, dx=0, dy=0):
    o = torch.zeros(len(x), M, M); a = (M - x.shape[1]) // 2
    o[:, a:a + x.shape[1], a:a + x.shape[2]] = x
    return torch.roll(o, (dy, dx), (1, 2))

def windows(n):
    k = 6 if n > 4 else 4; h = 8
    W = torch.zeros(n, M, M)
    for i in range(n):
        q, c = divmod(i, 5) if n > 4 else divmod(i, 2)
        y, z = (6 + q * 13, 4 + c * 12) if n > 4 else (14 + q * 20, 14 + c * 24)
        W[i, y:y + h, z:z + h] = 1
    return W

def forward(P, X, R, W, err=None, g=None):
    u = EDGE * torch.ones(len(X), M, M, dtype=torch.complex64)
    D = torch.exp(1j * np.pi * X)
    for i in range(PL):
        if i % (PL // R) == 0: u = u * D
        p = P[i]
        if err: 
            if err.get("lvl"): p = torch.round(torch.remainder(p, 2*np.pi) / (2*np.pi) * err["lvl"]) / err["lvl"] * 2*np.pi
            if err.get("ph"): p = p + 2*np.pi * err["ph"] * torch.randn(p.shape, generator=g)
            if err.get("sh"): p = torch.roll(p, tuple(torch.randint(-err["sh"], err["sh"] + 1, (2,), generator=g).tolist()), (0, 1))
        u = torch.fft.ifft2(torch.fft.fft2(u * torch.exp(1j * p)) * PROP) * EDGE
    I = torch.einsum("bij,nij->bn", u.abs() ** 2, W); n = len(W) // 2
    light = (I.sum(1) / (EDGE ** 2).sum()).mean()
    return (I[:, :n] - I[:, n:]) / (I.sum(1, keepdim=True) + 1e-6), light

def job(a):
    task, R, steps, tr = a; torch.set_num_threads(1); torch.manual_seed(R); g = torch.Generator().manual_seed(7)
    n = 10 if task == "цифры" else 2; W = windows(2 * n)
    X, y = digits(True) if task == "цифры" else parity()
    P = (torch.randn(PL, M, M) * .1).requires_grad_(); s = torch.tensor(2.5, requires_grad=True)
    opt = torch.optim.Adam([{"params": [P], "lr": .05}, {"params": [s], "lr": .03}])
    sch = torch.optim.lr_scheduler.OneCycleLR(opt, [.08, .03], total_steps=steps)
    for _ in range(steps):
        i = torch.randint(len(X), (64,)) if task == "цифры" else torch.arange(64)
        dx, dy = (torch.randint(-3, 4, (2,)).tolist() if task == "цифры" else (0, 0))
        z, _l = forward(P, put(X[i], dx, dy), R, W, tr, None)
        L = torch.nn.functional.cross_entropy(z * s.exp(), y[i]); opt.zero_grad(); L.backward(); opt.step(); sch.step()
    Xt, yt = digits(False) if task == "цифры" else (X, y); Xt = put(Xt); out = {}
    with torch.no_grad():
        for k, e in {"точный": None, "16 уровней": {"lvl": 16}, "ошибка фазы 5%": {"ph": .05}, "10%": {"ph": .1}, "20%": {"ph": .2},
                     "сдвиг пластинок до 1 точки": {"sh": 1}}.items():
            v = [forward(P, Xt, R, W, e, g) for _ in range(1 if not e or "lvl" in e else 4)]
            out[k] = round(float(np.mean([(q[0].argmax(1) == yt).float().mean() for q in v])), 3)
            if not e: out["света дошло до датчиков"] = round(float(v[0][1]), 3)
    return task, R, str(tr), out

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); t = time.time(); st = int(sys.argv[1]) if len(sys.argv) > 1 else 300
    old = {"ph": .03}
    J = [(k, R, st, old) for k in ("цифры", "чётность") for R in (1, 2, 4)]
    if "robust" in sys.argv: J = [(k, R, st, e) for k, R in (("цифры", 2), ("цифры", 4), ("чётность", 4)) for e in ({"ph": .1}, {"ph": .1, "sh": 1})]
    with ProcessPoolExecutor(6) as ex: res = list(ex.map(job, J))
    for q in res: print(*q)
    name = "itog_kuba_zakalka.json" if "robust" in sys.argv else "itog_kuba.json"
    (OUT / name).write_text(json.dumps([dict(задача=a, раз=b, обучен_с=c, **d) for a, b, c, d in res], ensure_ascii=False, indent=1), "utf-8")
    print("секунд", round(time.time() - t))
