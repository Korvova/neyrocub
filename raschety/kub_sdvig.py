"""Учим куб терпеть сдвиг пластинок. Точка = 25 мкм. Сдвиг каждой пластинки случайный, до s точек по каждой оси, ОТНОСИТЕЛЬНО первой
(общий сдвиг всего куба убирает программа: двигает картинку на экране).
 учёба:      kub_sdvig.py uchit ШАГОВ ПОТОКОВ   - варианты (пластинок, размер точки, отрезков по 50 мм в зазоре, сдвиг при учёбе)
 подстройка: kub_sdvig.py ekran ШАГОВ ПОТОКОВ   - старый куб собран криво и склеен; меняется только узор экрана на входе (= плоскость 1-й пластинки)
Проверка: целые новые задачи (спрятанные предложения), у каждой задачи своя случайная сборка куба."""
import json, sys, time, random
from concurrent.futures import ProcessPoolExecutor
import numpy as np, torch
import kub_zadacha as k
from kub_zadacha import *
VAR = {"4 пластинки, прививка 25 мкм": (4, 1, 1, 1), "4 пластинки, прививка 100 мкм": (4, 1, 1, 4), "4 пластинки, точка 50 мкм, прививка 100": (4, 2, 2, 4),
       "2 пластинки, прививка 100 мкм": (2, 1, 2, 4), "2 пластинки, точка 50 мкм, прививка 100": (2, 2, 4, 4), "1 пластинка": (1, 1, 4, 0)}

class Sd(k.Cube):
    def __init__(s, pl, blk, hop): super().__init__(); s.pl, s.blk, s.hop, s.sh, s.fix = pl, blk, hop, 0, None; s.TH = (torch.randn(pl, M // blk, M // blk) * .05).requires_grad_()
    def shifts(s, g): return s.fix if s.fix is not None else [[(0, 0)] + [(random.randint(-s.sh, s.sh), random.randint(-s.sh, s.sh)) for _ in range(s.pl - 1)] for _ in range(g)]
    def fly(s, u, mode, deg, cam=.03):
        u = (u + s.A[mode].exp() * MODE[mode][None, :, None]) * EDGE / 2; B = len(u); g = 4 if B == 64 and s.fix is None else 1; S = s.shifts(g)
        for i in range(s.pl):
            T = s.TH[i].repeat_interleave(s.blk, 0).repeat_interleave(s.blk, 1); T = torch.stack([torch.roll(T, S[j][i], (0, 1)) for j in range(g)]).repeat_interleave(B // g, 0)
            u = u * torch.exp(2j * (T + np.deg2rad(deg) * torch.randn(M, M)))
            for _ in range(s.hop): u = torch.fft.ifft2(torch.fft.fft2(u) * PROP) * EDGE
        I = torch.einsum("bij,nij->bn", u.abs() ** 2, WIN); I = I / I.mean(1, keepdim=True); return (I + cam * torch.randn(I.shape)) * s.g.exp()

def batch(r):
    S, Y = [], []
    for _ in range(64):
        v = r.random()
        if v < .78: j, x, y = r.choice(SHOW); S.append(fill(THROW[j], x, y)); Y.append((x, y))
        elif v < .95: x = r.randrange(n); S.append(fill(r.choice(BEGIN), x)); Y.append((x, 8))
        else: S.append(r.choice(ASK)); Y.append((-100, 9))
    fa, at, nxt = torch.zeros(64, n, n), [], []
    for i in range(64):
        nx, path = world(r, r.randint(1, 5)); x = r.choice(path) if r.random() < .7 else r.randrange(n)
        for u, w in nx.items(): fa[i, u, w] = 1
        at.append(x); nxt.append(nx.get(x, 8))
    return S, torch.tensor(Y), fa, torch.tensor(at), torch.tensor(nxt)
def loss(c, r):
    ce = torch.nn.functional.cross_entropy; S, Y, fa, at, nxt = batch(r); A, B = c.read(S); return ce(A, Y[:, 0]) + ce(B, Y[:, 1]) + ce(c.step(fa, at), nxt)
def exam(c, m, R):                               # у каждой задачи куб собран заново (или склеен, если c.fix)
    ok = []; f = c.fix
    for _ in range(m):
        S, nx, path = story(R, R.randint(1, 5)); c.fix = f or c.shifts(1); _, got, stop = solve(c, S); ok.append(stop and got[-1] == path[-1])
    c.fix = f; return round(float(np.mean(ok)), 3)

def job(a):
    name, seed, steps, th, m = a; pl, blk, hop, s = VAR[name]; torch.set_num_threads(th); torch.manual_seed(seed); random.seed(seed); r = random.Random(seed); t = time.time(); c = Sd(pl, blk, hop)
    opt = torch.optim.Adam([{"params": [c.TH], "lr": .025}, {"params": [c.A, c.g], "lr": .02}]); sch = torch.optim.lr_scheduler.OneCycleLR(opt, [.04, .03], total_steps=steps)
    for q in range(steps):
        c.sh = min(s, int((s + 1) * q / (steps * .4))); L = loss(c, r); opt.zero_grad(); L.backward(); opt.step(); sch.step(); assert torch.isfinite(L)
        if (q + 1) % max(1, steps // 4) == 0: print(f"{name}: сделано {100 * (q + 1) // steps}%, {time.time() - t:.0f} с, ошибка {L.item():.2f}", flush=True)
    o = {"вариант": name, "зерно": seed, "точек": c.TH.numel()}; R = random.Random(77)
    with torch.no_grad():
        for s in ((0,) if pl == 1 else (0, 1, 2, 4, 8)): c.sh = s; o[f"сдвиг {25 * s} мкм"] = exam(c, m, R)
    if steps > 100: np.savez(OUT / f"kub_sdvig_{list(VAR).index(name)}_{seed}.npz", ugly=c.TH.detach().numpy().astype(np.float16), a=c.A.detach().numpy(), g=c.g.item())
    return {**o, "секунд": round(time.time() - t)}

def tune(a):
    s, seed, steps, th, m = a; torch.set_num_threads(th); torch.manual_seed(seed); random.seed(seed); r = random.Random(seed); t = time.time(); z = np.load(OUT / "kub_zadacha_0.npz"); c = Sd(4, 1, 1)
    old = torch.tensor(z["ugly"].astype(np.float32)); c.A = torch.tensor(z["a"]); c.g = torch.tensor(float(z["g"])); c.TH = old; c.sh = s; c.fix = c.shifts(1); D = torch.zeros(M, M).requires_grad_()
    with torch.no_grad(): o = {"сдвиг, мкм": 25 * s, "сборка": seed, "до подстройки": exam(c, m, random.Random(77))}
    opt = torch.optim.Adam([D], lr=.03); sch = torch.optim.lr_scheduler.OneCycleLR(opt, .05, total_steps=steps)
    for q in range(steps): c.TH = torch.cat([(old[0] + D)[None], old[1:]]); L = loss(c, r); opt.zero_grad(); L.backward(); opt.step(); sch.step(); assert torch.isfinite(L)
    with torch.no_grad(): c.TH = torch.cat([(old[0] + D)[None], old[1:]]); o["после подстройки"] = exam(c, m, random.Random(77))
    print(o, f"{time.time() - t:.0f} с", flush=True); return o

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); mode, st, th = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); m = 60 if st > 100 else 3
    if mode == "uchit":
        with ProcessPoolExecutor(6) as ex: R = list(ex.map(job, [(v, 0, st, th, m) for v in VAR]))
    else:
        with ProcessPoolExecutor(3) as ex: R = list(ex.map(tune, [(s, sd, st, th, m) for s in (1, 4) for sd in (0, 1, 2)]))
    for r in R: print(json.dumps(r, ensure_ascii=False))
    if st > 100: (OUT / f"itog_sdvig_{mode}.json").write_text(json.dumps(R, ensure_ascii=False, indent=1), "utf-8")
