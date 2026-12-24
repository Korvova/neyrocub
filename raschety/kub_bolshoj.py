"""Помогает ли размер: тот же куб на волнах смысла, но разное число точек и слоёв. kub_bolshoj.py шагов потоков"""
import json, sys, time, random
from concurrent.futures import ProcessPoolExecutor
import numpy as np, torch
from model_kuba import OUT
from sravnenie import ANS, K
from kub_smysla import SETS, NAMES, S, HARD, WORDS, MEAN, D, WP, wenc

class Cube:
    def __init__(s, M, PL):
        s.M, s.PL = M, PL; f = torch.fft.fftfreq(M, 25e-6); r = torch.arange(M) - M / 2 + .5; x = torch.arange(M) / M * 2 * np.pi; z = M // 128
        s.PROP = torch.exp(-1j * np.pi * .65e-6 / 1.5 * 50e-3 * (f[:, None] ** 2 + f[None] ** 2)).to(torch.complex64)
        e = torch.exp(-((r.abs() / (M * .4766)) ** 20)); s.EDGE = e[:, None] * e[None]
        s.AX = torch.exp(1j * (torch.arange(D) - D // 2)[:, None] * x[None]); s.WY = torch.exp(1j * ((torch.arange(WP) - WP / 2 + .5) * 8)[:, None] * x[None])
        s.WIN = torch.zeros(K, M, M)
        for i in range(K): b, a = divmod(i, 6); s.WIN[i, (13 + 18 * b) * z:(23 + 18 * b) * z, (13 + 18 * a) * z:(23 + 18 * a) * z] = 1
        s.TH = (torch.randn(PL, M, M) * .05).requires_grad_(); s.A = torch.zeros(D, 2).requires_grad_(); s.g = torch.tensor(0.).requires_grad_()
    def __call__(s, V, deg=2., sh=0, cam=.03):
        u = torch.einsum("bpd,dx,py->byx", V * torch.exp(s.A[:, 0]) * torch.exp(1j * s.A[:, 1]), s.AX, s.WY) * s.EDGE
        for i in range(s.PL):
            t = s.TH[i] + np.deg2rad(deg) * torch.randn(s.M, s.M)
            if sh: t = torch.roll(t, tuple(random.choice((-sh, 0, sh)) for _ in range(2)), (0, 1))
            u = torch.fft.ifft2(torch.fft.fft2(u * torch.exp(2j * t)) * s.PROP) * s.EDGE
        I = torch.einsum("bij,nij->bn", u.abs() ** 2, s.WIN); I = I / I.mean(1, keepdim=True); return (I + cam * torch.randn(I.shape)) * s.g.exp()

def job(a):
    M, PL, seed, steps, th = a; torch.set_num_threads(th); torch.manual_seed(seed); random.seed(seed); rng = random.Random(seed); t = time.time(); c = Cube(M, PL); name = f"{M}x{M}, слоёв {PL}, зерно {seed}"
    opt = torch.optim.Adam([{"params": [c.TH], "lr": .025}, {"params": [c.A, c.g], "lr": .02}]); sch = torch.optim.lr_scheduler.OneCycleLR(opt, [.04, .03], total_steps=steps)
    for k in range(steps):
        B = rng.choices(S[0], k=64); X = wenc([rng.choice(("", "", "", "ну ", "а ")) + q for q, _ in B]); w = X < len(WORDS)
        keep = torch.rand(X.shape) > .1; keep |= ~(keep & w).any(1, keepdim=True); V = (MEAN[X] + .05 * torch.randn(*X.shape, D) * w[..., None]) * keep[..., None]
        L = torch.nn.functional.cross_entropy(c(V), torch.tensor([ANS.index(a_) for _, a_ in B])); opt.zero_grad(); L.backward(); opt.step(); sch.step(); assert torch.isfinite(L)
        if (k + 1) % max(1, steps // 5) == 0: print(f"{name}: сделано {100 * (k + 1) // steps}%, прошло {time.time() - t:.0f} с", flush=True)
    def acc(Z, **kw):
        X = wenc([q for q, _ in Z])
        with torch.no_grad(): p = torch.cat([c(MEAN[X[i:i + 64]], **kw).argmax(1) for i in range(0, len(X), 64)]).tolist()
        return round(float(np.mean([ANS[j] == a_ for j, (_, a_) in zip(p, Z)])), 3), p
    o = {n: acc(z)[0] for n, z in zip(NAMES, SETS)}
    for n, kw in (("поворот 5°", dict(deg=5.)), ("поворот 9°", dict(deg=9.)), ("пластинки съехали на 1 точку", dict(sh=1))): o["новая пара, " + n] = acc(SETS[1], **kw)[0]
    o["примеры"] = [(q, ANS[j], a_) for (q, a_), j in zip(HARD, acc(HARD)[1])]
    if steps > 100: np.savez(OUT / f"kub_{M}x{PL}_{seed}.npz", ugly=c.TH.detach().numpy().astype(np.float16), osi=c.A.detach().numpy())
    return {"точек": PL * M * M, "сторона": M, "слоёв": PL, "зерно": seed, **o, "секунд": round(time.time() - t)}

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); st, th = int(sys.argv[1]), int(sys.argv[2])
    with ProcessPoolExecutor(4) as ex: R = list(ex.map(job, [(*j, st, th) for j in ((256, 8, 0), (256, 8, 1), (256, 4, 0), (128, 8, 0), (128, 4, 0))]))
    for r in R: print({k: v for k, v in r.items() if k != "примеры"})
    if st > 100: (OUT / "itog_bolshoj.json").write_text(json.dumps(R, ensure_ascii=False, indent=1), "utf-8")
