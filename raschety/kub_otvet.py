"""Вопрос целиком = одна голограмма (буква = шаг линий, место = наклон) -> 4 пластинки 128x128, вес = угол поворота
полуволновой пластинки (сдвиг волны = 2 угла) -> сразу весь ответ: 24 места x 48 букв светятся за одну вспышку.
Уроки в uroki.txt и суммы написал Claude. Проверка: формулировки и суммы, которых в обучении не было."""
import json, sys, time, random
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import numpy as np, torch
from model_kuba import OUT
ABC = " .,абвгдеёжзийклмнопрстуфхцчшщъыьэюя0123456789?!+"; N = len(ABC); ID = {c: i for i, c in enumerate(ABC)}
M, PL, PX, QL, AL = 128, 4, 25e-6, 32, 24
f = torch.fft.fftfreq(M, PX); PROP = torch.exp(-1j * np.pi * .65e-6 / 1.5 * 50e-3 * (f[:, None] ** 2 + f[None] ** 2)).to(torch.complex64)
r = torch.arange(M) - M / 2 + .5; EDGE = torch.exp(-((r.abs() / 61) ** 20)); EDGE = EDGE[:, None] * EDGE[None]; x_ = torch.arange(M) / M * 2 * np.pi
KX = torch.exp(1j * (torch.arange(N) - N // 2)[:, None] * x_[None]); KY = torch.exp(1j * ((torch.arange(QL) - QL / 2) * 2)[:, None] * x_[None])
WX = torch.zeros(N, M); WY = torch.zeros(AL, M)
for i in range(N): WX[i, 8 + 2 * i + (i // 8) * 1:8 + 2 * i + (i // 8) * 1 + 2] = 1
for i in range(AL): WY[i, 5 + 5 * i:8 + 5 * i] = 1

def enc(s, L): return [ID[c] for c in s[:L].ljust(L)]
def data():
    R = random.Random(3); tr, new, dress = [], [], []; PRE = ["", "", "", "ну ", "а ", "эй ", "слушай "]
    for l in open(OUT / "uroki.txt", encoding="utf-8").read().strip().split("\n"):
        a, q = l.split(" = "); q = q.split("|"); h = R.randrange(1, len(q))          # одну формулировку прячем целиком
        for i, s in enumerate(q):
            if i == h: new.append((s, a)); continue
            v = sorted({p + s + e for p in PRE for e in ("", "?", "!") if len(p + s + e) <= QL}); R.shuffle(v)
            tr += [(z, a) for z in v[2:]]; dress += [(z, a) for z in v[:2]]
    S = [(a, b) for a in range(1, 10) for b in range(1, 10)]; R.shuffle(S); F = ["{}+{}", "сколько будет {}+{}", "посчитай {}+{}"]
    return tr, dress, new, [(w.format(a, b), str(a + b)) for a, b in S[14:] for w in F], [(w.format(a, b), str(a + b)) for a, b in S[:14] for w in F]

def flash(TH, A, X, cam=0., deg=0., ring=False):
    u = EDGE * torch.einsum("bpx,py->byx", torch.exp(A[X, 0] + 1j * A[X, 1])[..., None] * KX[X], KY) / QL ** .5
    for i in range(PL):
        t = TH[i] + (np.deg2rad(deg) * torch.randn(M, M) if deg else 0)
        u = torch.fft.ifft2(torch.fft.fft2(u * torch.exp(2j * t)) * PROP) * EDGE
        if ring and i == PL // 2 - 1:                                            # камера + порог + новая голограмма
            c = u.real; c = c / c.square().mean((1, 2), keepdim=True).sqrt(); u = EDGE * torch.tanh(1.5 * (c + cam * torch.randn(c.shape))) + 0j
    I = torch.einsum("bij,ai,nj->ban", u.abs() ** 2, WY, WX); I = I / I.mean((1, 2), keepdim=True)
    return I + cam * torch.randn(I.shape) if cam else I

def near(tr, te):
    g = lambda s: Counter((" " + s + " ")[i:i + 3] for i in range(len(s))); T = [(g(q), a) for q, a in tr]
    def sim(u, v): return sum((u & v).values()) / (sum(u.values()) * sum(v.values())) ** .5
    return round(np.mean([max(T, key=lambda t: sim(g(q), t[0]))[1] == a for q, a in te]), 3)

def job(a):
    noise, steps, th, ring, shift = a; torch.set_num_threads(th); torch.manual_seed(0); rng = random.Random(0); tr, dress, new, sm, smn = data(); t = time.time()
    TH = (torch.randn(PL, M, M) * .05).requires_grad_(); A = torch.zeros(N, 2).requires_grad_(); s = torch.tensor(0.).requires_grad_()
    opt = torch.optim.Adam([{"params": [TH], "lr": .025}, {"params": [A, s], "lr": .02}]); sch = torch.optim.lr_scheduler.OneCycleLR(opt, [.04, .03], total_steps=steps)
    for _ in range(steps):
        B = rng.choices(tr, k=44) + rng.choices(sm, k=20); Q = [list(q) for q, _ in B]
        for q in Q:
            if rng.random() < .15: q[rng.randrange(len(q))] = rng.choice(ABC[3:36])                                  # опечатки
        X = torch.tensor([enc(" " * (rng.randrange(min(8, QL - len(q)) + 1) if shift else 0) + "".join(q), QL) for q in Q]); Y = torch.tensor([enc(a, AL) for _, a in B])
        L = torch.nn.functional.cross_entropy((flash(TH, A, X, .03, noise, ring) * s.exp()).flatten(0, 1), Y.flatten(), reduction="none").view(Y.shape)
        W = torch.where(Y == 0, .25, 1.); opt.zero_grad(); ((L * W).sum() / W.sum()).backward(); opt.step(); sch.step()
    def say(Z, deg=0.):
        with torch.no_grad(): return ["".join(ABC[j] for j in r).rstrip() for k in range(0, len(Z), 64) for r in flash(TH, A, torch.tensor([enc(q, QL) for q, _ in Z[k:k + 64]]), .03, deg, ring).argmax(2).tolist()]
    D = sorted({a for _, a in tr + sm + smn}); DI = torch.tensor([enc(a, AL) for a in D])
    def book(Z, deg=0.):                                                          # пластинка-словарь: какой из известных ответов похож сильнее
        with torch.no_grad():
            return [D[j] for k in range(0, len(Z), 64) for j in (lambda LP: torch.stack([LP[:, torch.arange(AL), d].sum(1) for d in DI], 1).argmax(1).tolist())(torch.log_softmax(flash(TH, A, torch.tensor([enc(q, QL) for q, _ in Z[k:k + 64]]), .03, deg, ring) * s.exp(), 2))]
    bacc = lambda Z, d=0.: round(float(np.mean([p == a for p, (_, a) in zip(book(Z, d), Z)])), 3)
    acc = lambda Z, d=0.: round(float(np.mean([p == a for p, (_, a) in zip(say(Z, d), Z)])), 3)
    o = {"знакомые": acc(tr[::7]), "новая обёртка": acc(dress), "новая формулировка": acc(new), "суммы знакомые": acc(sm), "суммы новые": acc(smn),
         "со словарём": {"обёртка": bacc(dress), "формулировка": bacc(new), "суммы новые": bacc(smn), "поворот 5°": bacc(dress, 5), "поворот 9°": bacc(dress, 9)},
         **{f"поворот неточен на {d}°, новая обёртка": acc(dress, d) for d in (2, 5, 9)}, "примеры": [(q, p) for (q, _), p in zip(new[:40] + smn[:6], book(new[:40] + smn[:6]))], "секунд": round(time.time() - t)}
    if steps > 100: np.savez(OUT / f"kub_otvet_{noise}_{int(ring)}{int(shift)}.npz", ugly=TH.detach().numpy(), bukvy=A.detach().numpy())
    return noise, ring, shift, o

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); st = int(sys.argv[1]); tr, dress, new, sm, smn = data()
    print("уроков", len(tr), "+ сумм", len(sm), "точек", PL * M * M, "| поиск похожего вопроса:", {"обёртка": near(tr, dress), "формулировка": near(tr, new)}, flush=True)
    with ProcessPoolExecutor(3) as ex: res = list(ex.map(job, [(2., st, 4, False, False), (2., st, 4, False, True), (2., st, 4, True, True)]))
    for q in res: print(*q)
    if st > 100: (OUT / "itog_kub_otvet_slovar.json").write_text(json.dumps([dict(учили_с_неточностью_градусов=a, второй_круг=c, сдвиг_вопроса=d, **b) for a, c, d, b in res], ensure_ascii=False, indent=1), "utf-8")
