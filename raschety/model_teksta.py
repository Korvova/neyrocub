"""Куб пишет текст по буквам. 12 последних букв -> одна фазовая голограмма (у каждой буквы свой узор,
место буквы = место на экране) -> 8 пластинок -> 36 точек, самая яркая = следующая буква.
Текст: простые сказки из шаблонов; проверка на предложениях, которых в обучении не было."""
import json, sys, time, random
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
import numpy as np, torch
from model_kuba import M, PL, PROP, EDGE, OUT
ABC = " .,абвгдеёжзийклмнопрстуфхцчшщъыьэюя"; N = len(ABC); C = 12; ID = {c: i for i, c in enumerate(ABC)}
HE = "кот волк заяц медведь петух гусь ёжик дракон".split(); SHE = "лиса мышка коза сова белка утка собака рыбка".split()
ADJ = "добр хитр умн весел храбр голодн смешн важн".split()
PL_ = "в лесу|у реки|под горой|на поляне|в старом доме|за морем".split("|")
OBJ = "мёд|яблоко|сыр|гриб|золотой ключ|тёплый хлеб|красный мяч|большой орех".split("|")
VB = "наш|потерял|спрятал|принёс|увидел|съел".split("|")

def sentence(r):
    he = r.random() < .5; w = r.choice(HE if he else SHE); a = r.choice(ADJ) + ("ый" if he else "ая"); t = r.randrange(5)
    v = r.choice(VB); v = {"наш": ("нашёл", "нашла"), "принёс": ("принёс", "принесла"), "съел": ("съел", "съела")}.get(v, (v, v + "а"))[not he]
    a = a.replace("веселый", "весёлый").replace("веселая", "весёлая"); p, o = r.choice(PL_), r.choice(OBJ); f = r.choice(HE)
    return [f"жил {a} {w} {p}." if he else f"жила {a} {w} {p}.", f"{p} {w} {v} {o}.", f"{a} {w} {v} {o}.",
            f"пришёл {f}, и {w} {v} {o}.", f"{w} {'был' if he else 'была'} {'рад' if he else 'рада'}, {f} тоже."][t]

def corpus():
    r = random.Random(1); S = sorted({sentence(r) for _ in range(12000)}); r.shuffle(S); k = len(S) // 10
    enc = lambda s: torch.tensor([ID[c] for c in " ".join(s)]); return enc(S[k:]), enc(S[:k]), len(S)

def ctx(T, i): return T[i[:, None] + torch.arange(C)], T[i + C]
WIN = torch.zeros(N, M, M)
for _i in range(N): _y, _x = divmod(_i, 6); WIN[_i, 4 + _y * 10:10 + _y * 10, 4 + _x * 10:10 + _x * 10] = 1

def forward(P, E, X, R, ring, cam=0., ph=None):
    s = E[X].reshape(-1, 3, 4, 7, 7).permute(0, 1, 3, 2, 4).reshape(-1, 21, 28)
    s = torch.nn.functional.pad(s.repeat_interleave(2, 1).repeat_interleave(2, 2), (4, 4, 11, 11)); D = torch.exp(1j * s)
    u = EDGE + 0j
    for i in range(PL):
        if (i == 0) if ring else (i % (PL // R) == 0): u = u * D
        p = P[i] if ph is None else P[i] + ph[i]
        u = torch.fft.ifft2(torch.fft.fft2(u * torch.exp(1j * p)) * PROP) * EDGE
        if ring and (i + 1) % (PL // R) == 0 and i + 1 < PL:
            c = u.real; c = c / c.square().mean((1, 2), keepdim=True).sqrt(); u = EDGE * torch.tanh(1.5 * (c + cam * torch.randn(c.shape))) + 0j
    I = torch.einsum("bij,nij->bn", u.abs() ** 2, WIN); I = I / I.mean(1, keepdim=True)
    return I + cam * torch.randn(I.shape) if cam else I

def job(a):
    kind, R, steps = a; torch.set_num_threads(1); torch.manual_seed(0); T, V, _ = corpus(); t = time.time()
    if kind == "сеть": net = torch.nn.Sequential(torch.nn.Flatten(), torch.nn.Linear(C * N, 75), torch.nn.ReLU(), torch.nn.Linear(75, N)); par = list(net.parameters()); lr = .005
    else:
        P = (torch.randn(PL, M, M) * .1).requires_grad_(); E = (torch.rand(N, 7, 7) * 6.28).requires_grad_(); par = [P, E]; lr = .05
    s = torch.tensor(0., requires_grad=True); opt = torch.optim.Adam([{"params": par, "lr": lr}, {"params": [s], "lr": .02}])
    sch = torch.optim.lr_scheduler.OneCycleLR(opt, [lr * 1.6, .03], total_steps=steps)
    f = (lambda X, **k: net(torch.nn.functional.one_hot(X, N).float())) if kind == "сеть" else (lambda X, **k: forward(P, E, X, R, kind == "кольцо", **k) * s.exp())
    for _ in range(steps):
        X, y = ctx(T, torch.randint(len(T) - C, (64,))); L = torch.nn.functional.cross_entropy(f(X, cam=.03), y); opt.zero_grad(); L.backward(); opt.step(); sch.step()
    with torch.no_grad():
        i = torch.randperm(len(V) - C)[:2000]; X, y = ctx(V, i); z = torch.cat([f(q, cam=.03) for q in X.split(250)]); acc = (z.argmax(1) == y).float().mean().item()
        a5 = None if kind == "сеть" else torch.cat([f(q, cam=.03, ph=2 * np.pi * .05 * torch.randn(PL, M, M)) for q in X.split(250)]).argmax(1).eq(y).float().mean().item()
        x = [ID[c] for c in "жил добрый к"]; assert len(x) == C
        for _ in range(170): x.append(torch.multinomial(torch.softmax(f(torch.tensor([x[-C:]]))[0] * 1.5, 0), 1).item())
    return kind, R, {"угадано": round(acc, 3), "ошибка фазы 5%": a5 and round(a5, 3), "текст": "".join(ABC[i] for i in x), "секунд": round(time.time() - t)}

def tables():
    T, V, n = corpus(); T, V = T.tolist(), V.tolist(); out = {}
    for k in (0, 1, 2, 4, 12):
        D = [defaultdict(Counter) for _ in range(k + 1)]
        for j in range(k + 1):
            for i in range(j, len(T)): D[j][tuple(T[i - j:i])][T[i]] += 1
        ok = 0
        for i in range(C, len(V)):
            for j in range(k, -1, -1):
                q = D[j].get(tuple(V[i - j:i]))
                if q: ok += q.most_common(1)[0][0] == V[i]; break
        out[f"таблица по {k} буквам"] = round(ok / (len(V) - C), 3)
    return {"предложений": n, "букв": len(T), **out}

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); st = int(sys.argv[1]); B = tables(); print(B, flush=True)
    with ProcessPoolExecutor(6) as ex: res = list(ex.map(job, [("куб", 1, st), ("куб", 2, st), ("куб", 4, st), ("куб", 8, st), ("кольцо", 4, st), ("сеть", 1, st * 3)]))
    for q in res: print(*q)
    if st > 100: (OUT / "itog_teksta.json").write_text(json.dumps([B] + [dict(вид=a, раз=b, **c) for a, b, c in res], ensure_ascii=False, indent=1), "utf-8")
