"""Слово -> точка смысла (48 осей) -> волна (ось = шаг линий, число = яркость и знак) ; место слова = наклон. Куб 4x128x128 углов.
Сравнение: буквы / слова со случайными точками / слова с точками смысла. Трудный экзамен: незнакомые слова."""
import json, sys, time, random
from concurrent.futures import ProcessPoolExecutor
import numpy as np, torch
from model_kuba import OUT
from kub_otvet import ABC, N, M, PL, PROP, EDGE, x_, KX
from sravnenie import WIN, ANS, K, QL, KY, enc
from ekzamen_slova import S, HARD, SEEN, WORDS
SETS = list(S) + [HARD]; NAMES = ("обученные", "новая пара", "новая фраза", "новый разговор", "незнакомые слова"); D, WP = 48, 6
Z = np.load(OUT / "smysl.npz"); assert list(Z["slova"]) == WORDS; WI = {w: i for i, w in enumerate(WORDS)}
v = Z["s24"].astype(np.float64); seen = np.array([w in SEEN for w in WORDS]); v = v - v[seen].mean(0); v /= np.linalg.norm(v, axis=1, keepdims=True)
_, sv, ax = np.linalg.svd(v[seen] - v[seen].mean(0), full_matrices=False); v = v @ ax[:D].T / (sv[:D] ** .5); v /= np.linalg.norm(v, axis=1, keepdims=True)   # оси считаны только по словам уроков
MEAN = torch.tensor(np.vstack([v, np.zeros(D)]), dtype=torch.float32); R0 = torch.randn(MEAN.shape, generator=torch.Generator().manual_seed(1)); RAND = torch.nn.functional.normalize(R0, dim=1); RAND[-1] = 0
AX = torch.exp(1j * (torch.arange(D) - D // 2)[:, None] * x_[None]); WY = torch.exp(1j * ((torch.arange(WP) - WP / 2 + .5) * 8)[:, None] * x_[None])
wenc = lambda Q: torch.tensor([([WI[w] for w in q.split() if w in WI] + [len(WORDS)] * WP)[:WP] for q in Q])

def cube(kind, TH, A, X, V, deg=0., cam=.03):
    if kind == "буквы": u = torch.einsum("bpx,py->byx", torch.exp(A[X, 0] + 1j * A[X, 1])[..., None] * KX[X], KY) / QL ** .5
    else: u = torch.einsum("bpd,dx,py->byx", (V * torch.exp(A[:D, 0])) * torch.exp(1j * A[:D, 1]), AX, WY)
    u = u * EDGE
    for i in range(PL):
        u = torch.fft.ifft2(torch.fft.fft2(u * torch.exp(2j * (TH[i] + np.deg2rad(deg) * torch.randn(M, M)))) * PROP) * EDGE
    I = torch.einsum("bij,nij->bn", u.abs() ** 2, WIN); I = I / I.mean(1, keepdim=True); return I + cam * torch.randn(I.shape)

def job(a):
    who, kind, seed, steps, th = a; torch.set_num_threads(th); torch.manual_seed(seed); rng = random.Random(seed); t = time.time(); s = torch.tensor(0.).requires_grad_(); let = kind == "буквы"; T = MEAN if kind == "смысл" else RAND
    if who == "куб":
        TH = (torch.randn(PL, M, M) * .05).requires_grad_(); A = torch.zeros(N, 2).requires_grad_(); par = [{"params": [TH], "lr": .025}, {"params": [A, s], "lr": .02}]; mx = [.04, .03]; size = TH.numel()
        f = lambda X, V, deg=2.: cube(kind, TH, A, X, V, deg) * s.exp()
    else:
        I = QL * N if let else WP * D; H = 32 if let else 200; net = torch.nn.Sequential(torch.nn.Linear(I, H), torch.nn.ReLU(), torch.nn.Linear(H, K)); par = [{"params": net.parameters(), "lr": .003}, {"params": [s], "lr": .02}]; mx = [.005, .03]
        size = sum(p.numel() for p in net.parameters()); f = lambda X, V, deg=0.: net(torch.nn.functional.one_hot(X, N).float().flatten(1) if let else V.flatten(1) * 3)
    opt = torch.optim.Adam(par); sch = torch.optim.lr_scheduler.OneCycleLR(opt, mx, total_steps=steps)
    for k in range(steps):
        B = rng.choices(S[0], k=64); Q = [rng.choice(("", "", "", "ну ", "а ")) + q for q, _ in B]
        if let:
            Q = [list(q + rng.choice(("", "", "?", "!"))) for q in Q]
            for q in Q:
                if rng.random() < .15: q[rng.randrange(len(q))] = rng.choice(ABC[3:36])
            X = enc(["".join(q) for q in Q]); V = None
        else: X = wenc(Q); V = T[X]; V = V + .05 * torch.randn(V.shape) * (X < len(WORDS))[..., None]; keep = torch.rand(X.shape) > .1; keep |= ~(keep & (X < len(WORDS))).any(1, keepdim=True); V = V * keep[..., None]   # хотя бы одно слово остаётся, иначе света нет
        L = torch.nn.functional.cross_entropy(f(X, V), torch.tensor([ANS.index(a) for _, a in B])); opt.zero_grad(); L.backward(); opt.step(); sch.step(); assert torch.isfinite(L), 'счёт сломался'
        if who == "куб" and (k + 1) % max(1, steps // 5) == 0: print(f"{who} {kind} {seed}: сделано {100 * (k + 1) // steps}%", flush=True)
    def acc(Z_, **k):
        Q = [q for q, _ in Z_]; X = enc(Q) if let else wenc(Q)
        with torch.no_grad(): p = torch.cat([f(X[i:i + 64], None if let else T[X[i:i + 64]], **k).argmax(1) for i in range(0, len(X), 64)]).tolist()
        return round(float(np.mean([ANS[j] == a for j, (_, a) in zip(p, Z_)])), 3), p
    o = {n: acc(z)[0] for n, z in zip(NAMES, SETS)}
    if who == "куб": o["незнакомые слова, поворот 5°"] = acc(HARD, deg=5.)[0]; o["примеры"] = [(q, ANS[j], a) for (q, a), j in zip(HARD, acc(HARD)[1])]
    return who, kind, seed, {"чисел": size, **o, "секунд": round(time.time() - t)}

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); st = int(sys.argv[1]); res = [job(("сеть", k, sd, st * 5, 4)) for k in ("буквы", "случайные точки", "смысл") for sd in (0, 1)]
    for q in res: print(*q, flush=True)
    J = [("куб", k, sd, st, int(sys.argv[2]) if len(sys.argv) > 2 else 3) for k in ("смысл", "случайные точки") for sd in (0, 1)]   # куб на буквах посчитан раньше
    with ProcessPoolExecutor(4) as ex: c = list(ex.map(job, J))
    for q in c: print(*q)
    if st > 100: (OUT / "itog_smysl_kub.json").write_text(json.dumps([dict(кто=a, вход=b, зерно=s_, **o) for a, b, s_, o in res + c], ensure_ascii=False, indent=1), "utf-8")
