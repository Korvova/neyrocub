"""Кольцо: голограмма -> пластинки -> камера с опорным лучом -> порог в программе -> новая голограмма.
Пластинок всегда 8, меняется число кругов K (по 8/K пластинок на круг). Вопрос подаётся ОДИН раз.
Контроль: то же кольцо без порога. Запуск: model_kolca.py [шагов] [процессов]"""
import json, sys, time
from concurrent.futures import ProcessPoolExecutor
import numpy as np, torch
from model_kuba import M, PL, PROP, EDGE, OUT, digits, parity, put, windows

def forward(P, X, K, W, thr=True, cam=0., err=None, g=None):
    u = EDGE * torch.exp(1j * np.pi * X); step = PL // K
    for i in range(PL):
        p = P[i]
        if err is not None: p = torch.roll(p, err["sh"][i], (0, 1)) + err["ph"][i]
        u = torch.fft.ifft2(torch.fft.fft2(u * torch.exp(1j * p)) * PROP) * EDGE
        if (i + 1) % step == 0 and i + 1 < PL:              # камера + опорный луч видит знак волны
            c = u.real; rms = c.square().mean((1, 2), keepdim=True).sqrt()
            if cam: c = c + cam * rms * torch.randn(c.shape, generator=g)
            u = EDGE * (torch.tanh(1.5 * c / rms) if thr else c) + 0j
    I = torch.einsum("bij,nij->bn", u.abs() ** 2, W)
    if cam: I = I + cam * I.mean() * torch.randn(I.shape, generator=g)
    n = len(W) // 2
    return (I[:, :n] - I[:, n:]) / (I.sum(1, keepdim=True).abs() + 1e-6)

def bad(ph, sh, g):
    return {"ph": 2 * np.pi * ph * torch.randn(PL, M, M, generator=g),
            "sh": [tuple(torch.randint(-sh, sh + 1, (2,), generator=g).tolist()) for _ in range(PL)]}

def job(a):
    task, K, thr, seed, steps = a; torch.set_num_threads(1); torch.manual_seed(seed); g = torch.Generator().manual_seed(99)
    dig = task == "цифры"; W = windows(20 if dig else 4); X, y = digits(True) if dig else parity()
    P = (torch.randn(PL, M, M) * .1).requires_grad_(); s = torch.tensor(2.5, requires_grad=True)
    def train(n, lr, err=None, only_last=False):
        opt = torch.optim.Adam([{"params": [P], "lr": lr}, {"params": [s], "lr": .03}])
        sch = torch.optim.lr_scheduler.OneCycleLR(opt, [lr * 1.6, .03], total_steps=n)
        for _ in range(n):
            i = torch.randint(len(X), (64,)) if dig else torch.arange(64)
            d = torch.randint(-3, 4, (2,)).tolist() if dig else (0, 0)
            z = forward(P, put(X[i], *d), K, W, thr, .03, err)
            opt.zero_grad(); torch.nn.functional.cross_entropy(z * s.exp(), y[i]).backward()
            if only_last: P.grad[:-1] = 0
            opt.step(); sch.step()
    train(steps, .05)
    Xt, yt = digits(False) if dig else (X, y); Xt = put(Xt)
    def acc(err=None, cam=0., n=1):
        with torch.no_grad(): return float(np.mean([(forward(P, Xt, K, W, thr, cam, err, g).argmax(1) == yt).float().mean() for _ in range(n)]))
    o = {"точно": acc(), "камера 3%": acc(cam=.03), "камера 10%": acc(cam=.1),
         "фаза 5%": np.mean([acc(bad(.05, 0, g), .03) for _ in range(2)]), "фаза 10%": np.mean([acc(bad(.1, 0, g), .03) for _ in range(2)])}
    e = bad(.1, 1, g); e["ph"][-1] = 0; e["sh"][-1] = (0, 0)
    o["7 кривых пластинок"] = acc(e, .03); train(max(steps // 3, 2), .05, e, True); o["8-я записана на месте"] = acc(e, .03)
    return task, K, thr, seed, {k: round(float(v), 3) for k, v in o.items()}

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); t = time.time(); st = int(sys.argv[1]); w = int(sys.argv[2])
    J = [(k, K, thr, sd, st) for k in ("цифры", "чётность") for K, thr in ((1, True), (2, True), (4, True), (8, True), (4, False)) for sd in (0, 1)]
    if st < 20: J = J[:w]
    with ProcessPoolExecutor(w) as ex: res = list(ex.map(job, J))
    for q in res: print(*q)
    if st >= 20: (OUT / "itog_kolca.json").write_text(json.dumps([dict(задача=a, кругов=b, порог=c, зерно=d, **o) for a, b, c, d, o in res], ensure_ascii=False, indent=1), "utf-8")
    print("секунд", round(time.time() - t))
