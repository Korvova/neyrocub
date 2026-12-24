"""Кто лучше понимает новые вопросы: куб (65536 углов поворота) или обычная сеть того же размера.
Ответ = одна из 32 светящихся точек (дальше её превращает в текст пластинка-словарь)."""
import json, sys, time, random
from concurrent.futures import ProcessPoolExecutor
import numpy as np, torch
from model_kuba import OUT
from kub_otvet import ABC, N, M, PL, PROP, EDGE, x_, KX, near
from uroki2 import lessons
QL = 40; KY = torch.exp(1j * ((torch.arange(QL) - QL / 2) * 2)[:, None] * x_[None]); ID = {c: i for i, c in enumerate(ABC)}
SETS = lessons(); ANS = sorted({a for s in SETS for _, a in s}); K = len(ANS); NAMES = ("обученные", "новая пара", "новая фраза", "новый разговор")
WIN = torch.zeros(K, M, M)
for i in range(K): y, x = divmod(i, 6); WIN[i, 13 + 18 * y:23 + 18 * y, 13 + 18 * x:23 + 18 * x] = 1
enc = lambda Q: torch.tensor([[ID[c] for c in q[:QL].ljust(QL)] for q in Q])

def cube(kind, TH, A, X, cam=0., deg=0., sh=0):
    D = torch.einsum("bpx,py->byx", torch.exp(A[X, 0] + 1j * A[X, 1])[..., None] * KX[X], KY) / QL ** .5; u = EDGE * D
    for i in range(PL):
        t = TH[i] + (np.deg2rad(deg) * torch.randn(M, M) if deg else 0)
        if sh: t = torch.roll(t, tuple(random.choice((-sh, 0, sh)) for _ in range(2)), (0, 1))
        u = torch.fft.ifft2(torch.fft.fft2(u * torch.exp(2j * t)) * PROP) * EDGE
        if i == PL // 2 - 1 and kind != "куб, 1 вспышка":
            if kind == "куб, вопрос показан дважды": u = u * D
            else: c = u.real; c = c / c.square().mean((1, 2), keepdim=True).sqrt(); u = EDGE * torch.tanh(1.5 * (c + cam * torch.randn(c.shape))) + 0j
    I = torch.einsum("bij,nij->bn", u.abs() ** 2, WIN); I = I / I.mean(1, keepdim=True); return I + cam * torch.randn(I.shape) if cam else I

def job(a):
    kind, seed, steps, th = a; torch.set_num_threads(th); torch.manual_seed(seed); rng = random.Random(seed); t = time.time(); tr = SETS[0]; s = torch.tensor(0.).requires_grad_()
    if kind.startswith("куб"):
        TH = (torch.randn(PL, M, M) * .05).requires_grad_(); A = torch.zeros(N, 2).requires_grad_(); f = lambda X, **k: cube(kind, TH, A, X, **k) * s.exp(); par = [{"params": [TH], "lr": .025}, {"params": [A, s], "lr": .02}]; mx = [.04, .03]; size = TH.numel()
    else:
        net = torch.nn.Linear(QL * N, K) if kind == "сеть без порога" else torch.nn.Sequential(torch.nn.Linear(QL * N, 32), torch.nn.ReLU(), torch.nn.Linear(32, K))
        f = lambda X, **k: net(torch.nn.functional.one_hot(X, N).float().flatten(1)); par = [{"params": net.parameters(), "lr": .003}, {"params": [s], "lr": .02}]; mx = [.005, .03]; size = sum(p.numel() for p in net.parameters())
    opt = torch.optim.Adam(par); sch = torch.optim.lr_scheduler.OneCycleLR(opt, mx, total_steps=steps); kw = dict(cam=.03, deg=2.) if kind.startswith("куб") else {}
    for _ in range(steps):
        B = rng.choices(tr, k=64); Q = []
        for q, _a in B:
            q = rng.choice(("", "", "", "ну ", "а ")) + q + rng.choice(("", "", "?", "!")); q = list(q)
            if rng.random() < .15: q[rng.randrange(len(q))] = rng.choice(ABC[3:36])
            Q.append("".join(q))
        L = torch.nn.functional.cross_entropy(f(enc(Q), **kw), torch.tensor([ANS.index(a) for _, a in B])); opt.zero_grad(); L.backward(); opt.step(); sch.step()
    def acc(Z, **k):
        with torch.no_grad(): p = torch.cat([f(enc([q for q, _ in Z[i:i + 64]]), **{**kw, **k}).argmax(1) for i in range(0, len(Z), 64)]).tolist()
        return round(float(np.mean([ANS[j] == a for j, (_, a) in zip(p, Z)])), 3), p
    o = {n: acc(Z)[0] for n, Z in zip(NAMES, SETS)}
    if kind.startswith("куб"):
        o["новая пара, поворот 5°"], o["новая пара, поворот 9°"] = acc(SETS[1], deg=5.)[0], acc(SETS[1], deg=9.)[0]; o["новая пара, пластинки съехали на 1 точку"] = acc(SETS[1], sh=1)[0]
        for i in (1, 2, 3): o["примеры " + NAMES[i]] = [(q, ANS[j]) for (q, _), j in list(zip(SETS[i], acc(SETS[i])[1]))[::max(1, len(SETS[i]) // 8)]]
    return kind, seed, {"чисел": size, **o, "секунд": round(time.time() - t)}

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); st = int(sys.argv[1]); base = {n: float(near(SETS[0], Z)) for n, Z in zip(NAMES[1:], SETS[1:])}; print("вопросов", [len(z) for z in SETS], "ответов", K, "| поиск похожего:", base, flush=True)
    small = [job((k, sd, st * 5, 6)) for k in ("обычная сеть", "сеть без порога") for sd in (0, 1)]
    for q in small: print(*q, flush=True)
    with ProcessPoolExecutor(6) as ex: res = small + list(ex.map(job, [(k, sd, st, 2) for sd in (0, 1) for k in ("куб, 1 вспышка", "куб, вопрос показан дважды", "куб, порог посередине")]))
    for q in res[4:]: print(*q)
    if st > 100: (OUT / "itog_sravnenie.json").write_text(json.dumps([{"поиск похожего": base}] + [dict(кто=a, зерно=b, **c) for a, b, c in res], ensure_ascii=False, indent=1), "utf-8")
