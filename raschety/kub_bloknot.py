"""Рассуждение по шагам. Шестеро детей по кругу кидают мяч: кто -> кому (порядок каждый раз новый). Мяч у X, у кого он через k бросков?
Волна: 'A кидает B' = шаг линий A + наклон B. Начало, мысль в блокноте и число бросков имеют свои наклоны.
 вспышка        - всё сразу, один пролёт
 блокнот        - тот же куб k раз, мысль дописывается рядом с вопросом; учим только по конечному ответу
 блокнот вслух  - то же, но при учёбе подсказываем и промежуточные мысли
 без блокнота   - мысль ЗАМЕНЯЕТ вопрос (как было в прошлых кругах)
 сеть           - обычная сеть, один проход. Учим k=1..3, проверяем k=1..6 на порядках бросков, которых не было."""
import json, sys, time, random, itertools
from concurrent.futures import ProcessPoolExecutor
import numpy as np, torch
from model_kuba import M, PROP, EDGE, OUT
NAMES = "Маша Петя Коля Оля Дима Аня".split(); n = 6; PL = 4; x_ = torch.arange(M) / M * 2 * np.pi
wave = lambda kx, ky: torch.exp(1j * (kx * x_[None, :] + ky * x_[:, None]))
bx = [(i - 2.5) * 4 for i in range(n)]
FACT = torch.stack([torch.stack([wave(bx[a], (b - 2.5) * 3) for b in range(n)]) for a in range(n)])     # кто, кому
START, NOTE = (torch.stack([wave(bx[a], y) for a in range(n)]) for y in (-13, 13)); KW = torch.stack([wave((k - 2) * 4, -18) for k in range(4)])
WIN = torch.zeros(n, M, M)
for i in range(n): b, a = divmod(i, 3); WIN[i, 13 + 22 * b:25 + 22 * b, 8 + 18 * a:20 + 18 * a] = 1
P = [p for p in itertools.permutations(range(n)) if all(p[i] != i for i in range(n))]; random.Random(4).shuffle(P); TE, TR = torch.tensor(P[:53]), torch.tensor(P[53:])

def flash(TH, A, facts, start, note, kk, deg, cam=.03):
    a = torch.exp(A[:, 0] + 1j * A[:, 1]); u = 0
    if facts is not None: u = u + a[0] * FACT[torch.arange(n)[None], facts].sum(1) + a[1] * START[start]
    if note is not None: u = u + a[2] * torch.einsum("bn,nyx->byx", note + 0j, NOTE)
    if kk is not None: u = u + a[3] * KW[kk]
    u = u * EDGE / 2.5
    for i in range(PL): u = torch.fft.ifft2(torch.fft.fft2(u * torch.exp(2j * (TH[i] + np.deg2rad(deg) * torch.randn(M, M)))) * PROP) * EDGE
    I = torch.einsum("bij,nij->bn", u.abs() ** 2, WIN); I = I / (I.mean(1, keepdim=True) + 1e-6); return I + cam * torch.randn(I.shape)

def job(a):
    kind, seed, steps, th = a; torch.set_num_threads(th); torch.manual_seed(seed); t = time.time(); g = torch.tensor(0.).requires_grad_()
    if kind == "сеть":
        net = torch.nn.Sequential(torch.nn.Linear(n * n + n + 4, 310), torch.nn.ReLU(), torch.nn.Linear(310, n)); par = [{"params": net.parameters(), "lr": .003}]; mx = [.005]; size = sum(p.numel() for p in net.parameters()); steps *= 4
    else: TH = (torch.randn(PL, M, M) * .05).requires_grad_(); A = torch.zeros(4, 2).requires_grad_(); par = [{"params": [TH], "lr": .025}, {"params": [A, g], "lr": .02}]; mx = [.04, .03]; size = TH.numel()
    if kind == "вспышка": steps = int(steps * 2)                       # чтобы пролётов света при учёбе было поровну
    oh = lambda i, m: torch.nn.functional.one_hot(i, m).float()
    def run(F, s, k, deg=2., hard=False):                             # -> список мыслей (логиты) после каждого круга
        if kind == "сеть": return [net(torch.cat([oh(F, n).flatten(1), oh(s, n), oh(torch.full_like(s, min(k, 3)), 4)], 1))]
        if kind == "вспышка": return [flash(TH, A, F, s, None, torch.full_like(s, min(k, 3)), deg) * g.exp()]
        L, note = [], oh(s, n)                                        # в блокноте сначала записано, у кого мяч
        for j in range(k):
            z = flash(TH, A, None if kind == "без блокнота" and j else F, s, note, None, deg) * g.exp(); L.append(z); note = oh(z.argmax(1), n) if hard else torch.softmax(z, 1)
        return L
    def truth(F, s, k):
        o = []
        for _ in range(k): s = F[torch.arange(len(s)), s]; o.append(s)
        return o
    opt = torch.optim.Adam(par); sch = torch.optim.lr_scheduler.OneCycleLR(opt, mx, total_steps=steps); ce = torch.nn.functional.cross_entropy
    for q in range(steps):
        F = TR[torch.randint(len(TR), (64,))]; s = torch.randint(n, (64,)); k = 1 + q % 3; Z, Y = run(F, s, k), truth(F, s, k)
        L = sum(ce(z, y) for z, y in zip(Z, Y)) / k if kind == "блокнот вслух" else ce(Z[-1], Y[-1])
        opt.zero_grad(); L.backward(); opt.step(); sch.step(); assert torch.isfinite(L)
        if kind != "сеть" and (q + 1) % max(1, steps // 4) == 0: print(f"{kind} {seed}: сделано {100 * (q + 1) // steps}%, {time.time() - t:.0f} с", flush=True)
    F = TE.repeat_interleave(n, 0); s = torch.arange(n).repeat(len(TE))
    def acc(k, deg=2.):
        with torch.no_grad(): return round((run(F, s, k, deg, True)[-1].argmax(1) == truth(F, s, k)[-1]).float().mean().item(), 3)
    o = {"чисел": size, **{f"{k} шаг": acc(k) for k in range(1, 7)}}
    if kind.startswith("блокнот"):
        o["6 шагов, поворот 5°"], o["20 шагов"] = acc(6, 5.), acc(20); Z = run(F[10:11], s[10:11], 5, hard=True); tr = truth(F[10:11], s[10:11], 5)
        o["пример"] = {"броски": [f"{NAMES[i]}→{NAMES[j]}" for i, j in enumerate(F[10].tolist())], "мысли": [NAMES[s[10]]] + [NAMES[z.argmax(1).item()] for z in Z], "верно": [NAMES[y.item()] for y in tr]}
    return kind, seed, {**o, "секунд": round(time.time() - t)}

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); st = int(sys.argv[1]); small = [job(("сеть", sd, st, 6)) for sd in (0, 1)]
    with ProcessPoolExecutor(6) as ex: R = small + list(ex.map(job, [(k, sd, st, 2) for k in ("блокнот", "блокнот вслух", "вспышка", "без блокнота") for sd in (0, 1)]))
    for r in R: print(*r)
    if st > 100: (OUT / "itog_bloknot.json").write_text(json.dumps([dict(кто=a, зерно=b, **c) for a, b, c in R], ensure_ascii=False, indent=1), "utf-8")
