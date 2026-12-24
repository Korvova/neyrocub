"""Куб из решёток, который сам составляет ответ: один пролёт света = одно слово. Входных лучей 18 мест x 40 + 2 (в блокноте есть имя; ровный луч).
Места: 4 последних слова прошлой реплики куба, 8 слов вопроса, 6 последних слов начатого ответа. Рисунок слова на экране собирается из его кусочков по 3 буквы
(поэтому опечатки и новые формы слов не страшны); рисунки кусочков тоже учатся. Выход: на каждое слово R лучей, яркость окошка = вероятность слова."""
import json, sys, time, random
from concurrent.futures import ProcessPoolExecutor
import numpy as np, torch
from model_kuba import OUT
import razgovory as rz
SL, D, R_, BK = 18, 40, 4, 4096; NI = SL * D + 2
OUTW = ["<конец>"] + sorted({w for t in rz.T for f in (0, 1) for e in rz.flag(t, f) for w in e.split()}); OI = {w: i for i, w in enumerate(OUTW)}; V = len(OUTW)
def hsh(s):
    h = 7
    for c in s: h = (h * 31 + ord(c)) % 4294967296
    return h % (BK - 1) + 1
cache = {}
def buckets(w):
    if w not in cache: u = f"<{w}>"; g = [hsh(u)] + [hsh(u[i:i + 3]) for i in range(len(u) - 2)]; cache[w] = (g + [0] * 14)[:14]
    return cache[w]
def slots(ctx, q, pre): f = lambda ws, k: [""] * (k - len(ws[-k:])) + ws[-k:]; return f(ctx.split(), 4) + f(q.split(), 8) + f(["<ответ>"] + pre, 6)
enc = lambda rows: torch.tensor([[buckets(w) if w else [0] * 14 for w in r] for r in rows])
def typo(r, w):
    if len(w) < 4: return w
    i = r.randrange(1, len(w) - 1); return r.choice([w[:i] + w[i + 1:], w[:i] + w[i + 1] + w[i] + w[i + 2:], w[:i] + r.choice("аеиоклнрст") + w[i + 1:]])
class Base(torch.nn.Module):
    def code(s, B): e = s.E(B).sum(2); return (e / (e.pow(2).sum(-1, keepdim=True) + 1e-3).sqrt()).view(len(B), SL, D, 2)
class Cube(Base):
    def __init__(s): super().__init__(); s.E = torch.nn.Embedding(BK, 2 * D, padding_idx=0); s.P = torch.nn.Parameter(torch.randn(NI, V * R_, 2) * .3); s.p = torch.nn.Parameter(torch.tensor(1.)); s.err = (15., .3, .1); s.W = None
    def damage(s, W, dr, sm, er): W = W * (torch.exp(1j * np.deg2rad(dr) * torch.randn(NI, 1)) * (1 - sm * torch.rand(NI, 1))); return W + er * W.detach().abs().square().mean().sqrt() * torch.view_as_complex(torch.randn(*W.shape, 2)) / 2 ** .5 if er else W
    def forward(s, B, fl):
        x = torch.cat([torch.view_as_complex(s.code(B).contiguous()).flatten(1) , torch.stack([fl, torch.ones_like(fl)], 1) + 0j], 1); W = s.W if s.W is not None else s.damage(torch.view_as_complex(s.P), *s.err)
        I = (x @ W).abs().square().view(len(B), V, R_).sum(2); I = I / I.mean(1, keepdim=True); return s.p.exp() * torch.log((I + .03 * torch.randn(I.shape)).clamp_min(0) + .02)
class Net(Base):
    def __init__(s): super().__init__(); s.E = torch.nn.Embedding(BK, 2 * D, padding_idx=0); h = 2 * NI * V * R_ // (SL * D * 2 + 2 + V); s.n = torch.nn.Sequential(torch.nn.Dropout(.1), torch.nn.Linear(SL * D * 2 + 2, h), torch.nn.ReLU(), torch.nn.Dropout(.1), torch.nn.Linear(h, V))
    def forward(s, B, fl): return s.n(torch.cat([s.code(B).flatten(1), torch.stack([fl, torch.ones_like(fl)], 1)], 1))
shuffle = len(sys.argv) > 3
def pool(r, m):
    by = {}; [by.setdefault(t[0], []).append(t) for t in rz.T if t[0] != "сравнение, новая пара"]; N = list(by); w = [len(by[a]) ** .5 for a in N]; X, F, Y = [], [], []
    for _ in range(m):
        c, q, a, f, t0, _ = rz.sample(r, r.choice(by[r.choices(N, w)[0]])); qw = [typo(r, z) if r.random() < .05 else z for z in q.split()]; a = a.split()
        if r.random() < .1: qw = [r.choice(["ну", "а", "слушай", "скажи", "куб", "вот"])] + qw
        if len(qw) > 2 and t0 not in ("сравнение", "наоборот", "знакомство", "знакомство само") and shuffle:       # свободный порядок: сдвиг, перестановка соседних, лишнее слово
            if r.random() < .3: j = r.randrange(len(qw) - 1); qw[j], qw[j + 1] = qw[j + 1], qw[j]
            if r.random() < .3: qw.insert(r.randrange(len(qw) + 1), r.choice("же сегодня сейчас мне а ну вот там тебе просто пожалуйста вообще совсем слушай".split()))
            if r.random() < .15: qw.pop(r.randrange(len(qw)))
        for i in range(len(a) + 1): X.append(slots(c, " ".join(qw), a[:i])); F.append(f); Y.append(OI[a[i]] if i < len(a) else 0)
    return enc(X).short(), torch.tensor(F).float(), torch.tensor(Y)
def gen(net, L, temp=0., r=None):     # L: (прошлая реплика, вопрос, есть ли имя)
    A = [[] for _ in L]; live = list(range(len(L)))
    for _ in range(26):
        if not live: break
        z = net(enc([slots(L[i][0], L[i][1], A[i]) for i in live]), torch.tensor([float(L[i][2]) for i in live])); n = (torch.multinomial(torch.softmax(z / temp, 1), 1)[:, 0] if temp else z.argmax(1)).tolist()
        for i, w in zip(list(live), n): (live.remove(i) if w == 0 else A[i].append(OUTW[w]))
    return [" ".join(a) for a in A]
def tests():
    r = random.Random(99); H, seen = [], set()
    while len(H) < 300:
        t = r.choice(rz.T)
        if t[0].startswith("сравнение") or not any(rz.split(x)[True] for x in t[2]): continue
        t2 = (t[0], t[1], [x for x in t[2] if rz.split(x)[True]], t[3]); c, q, a, f, n, q0 = rz.sample(r, t2, True)
        if (c, q) in seen or any(q0 in rz.split(x)[False] for u in rz.T for x in u[2]): continue
        seen.add((c, q)); H.append((c, q, f, rz.valid(q0, f, c), n))
    P = [(c, q, f, rz.valid(q0, f, c), n) for t in rz.T if t[0] == "сравнение, новая пара" for c, q, a, f, n, q0 in [rz.sample(r, t)]]
    Fr = [(c, q, False, {e for t in rz.T if t[0] in nm.split("+") for e in rz.flag(t, False)}, nm) for c, q, nm in rz.FREE + rz.FREE2]
    return {"новая формулировка": H, "новая пара зверей": P, "свободные фразы": Fr[:len(rz.FREE)], "свободные фразы 2": Fr[len(rz.FREE):]}
def score(net, X): G = gen(net, X); return round(float(np.mean([g in x[3] for g, x in zip(G, X)])), 3), G
def job(a):
    global shuffle; shuffle = True; kind, seed, steps, th, _ = a; torch.set_num_threads(th); torch.manual_seed(seed); r = random.Random(seed); t = time.time(); net = Cube() if kind == "куб" else Net(); X, F, Y = pool(r, 40 * steps // 2 if steps < 100 else 45000); t1 = time.time() - t
    opt = torch.optim.Adam(net.parameters(), lr=.004 if kind == "куб" else .002); sch = torch.optim.lr_scheduler.OneCycleLR(opt, .01 if kind == "куб" else .004, total_steps=steps)
    for q in range(steps):
        i = torch.randint(len(Y), (256,)); L = torch.nn.functional.cross_entropy(net(X[i].int(), F[i]), Y[i]); opt.zero_grad(); L.backward(); opt.step(); sch.step(); assert torch.isfinite(L)
        if (q + 1) % max(1, steps // 5) == 0: print(f"{kind} {seed}: сделано {100 * (q + 1) // steps}%, {time.time() - t:.0f} с (уроки {t1:.0f} с), ошибка {L.item():.2f}", flush=True)
    net.eval(); TS = tests(); o = {"кто": kind, "зерно": seed, "чисел": sum(p.numel() for n, p in net.named_parameters() if not n.startswith("E")), "засветов": NI}
    with torch.no_grad():
        if kind == "куб": W0 = torch.view_as_complex(net.P); net.W = W0
        for k_, x in TS.items(): o[k_], G = score(net, x); o.setdefault("ответы", {})[k_] = [(c[-18:], q, g, g in v) for (c, q, f, v, n), g in list(zip(x, G)) if k_.startswith("свободные") or g not in v][:46]
        if kind == "куб":
            for nm, e in (("решётки с ошибкой 30%", (0, 0, .3)), ("полосы уплыли на 20°", (20, 0, 0)), ("поблекли до 50%", (0, .5, 0))): torch.manual_seed(1); net.W = net.damage(W0, *e); o["формулировка: " + nm] = score(net, TS["новая формулировка"])[0]
            net.W = W0; known = {e for t_ in rz.T for f in (0, 1) for e in rz.flag(t_, f)}; S = gen(net, TS["новая формулировка"], 1.); o["вслух по яркости: верно"] = round(float(np.mean([g in x[3] for g, x in zip(S, TS["новая формулировка"])])), 3)
            if steps > 100: np.savez(OUT / f"kub_chat_{seed}.npz", P=net.P.detach().numpy().astype(np.float16), E=net.E.weight.detach().numpy().astype(np.float16), p=net.p.item())
    return {**o, "секунд": round(time.time() - t)}
def nearest():                    # просто память: ответ самого похожего вопроса из учёбы
    TT = [t for t in rz.T if t[0] != "сравнение, новая пара"]; tr = [(c, q, a) for c, q, a, *_ in (rz.sample(random.Random(i), TT[i % len(TT)]) for i in range(20000))]; S = {}; [S.setdefault((c if c in (rz.ASKM, rz.ASKJ, rz.ASKN, rz.ASKD) else "", q), a) for c, q, a in tr]; K = [(k_, set(b for w in k_[1].split() for b in buckets(w)) - {0}, a) for k_, a in S.items()]; o = {}
    for nm, X in tests().items():
        ok = []
        for c, q, f, v, n in X: g = set(b for w in q.split() for b in buckets(w)) - {0}; cc = c if c in (rz.ASKM, rz.ASKJ, rz.ASKN, rz.ASKD) else ""; ok.append(max(K, key=lambda z: len(g & z[1]) / len(g | z[1]) + .2 * (z[0][0] == cc))[2] in v)
        o[nm] = round(float(np.mean(ok)), 3)
    return {"кто": "поиск похожего вопроса", **o}
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); st, th = int(sys.argv[1]), int(sys.argv[2]); print("слов в ответах", V, "решёток", NI * V * R_, "тесты", {k_: len(x) for k_, x in tests().items()}, flush=True)
    with ProcessPoolExecutor(4) as ex: nr = ex.submit(nearest); RR = list(ex.map(job, [("куб", 10, st, th, 1), ("куб", 11, st, th, 1), ("сеть", 10, st, th, 1), ("сеть", 11, st, th, 1)])) + [nr.result()]
    for r in RR: print(json.dumps({k_: v for k_, v in r.items() if k_ != "ответы"}, ensure_ascii=False))
    print(json.dumps(RR[0]["ответы"], ensure_ascii=False)[:9000 if st > 100 else 300])
    if st > 100: (OUT / "itog_chat2.json").write_text(json.dumps(RR, ensure_ascii=False, indent=1), "utf-8")
