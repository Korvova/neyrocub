"""Задача обычным текстом -> куб читает предложения по одному -> в блокноте факты волнами -> думает по кругу -> сам зажигает 'стоп'.
Один и тот же куб (4 x 128x128 углов) в двух режимах, режим = ещё одна волна на входе. Учим двум умениям отдельно
(прочитать предложение; сделать один шаг), целые задачи при учёбе НЕ показываем. В проверке каждое предложение с броском новое."""
import json, sys, time, random
from concurrent.futures import ProcessPoolExecutor
import numpy as np, torch
from model_kuba import OUT
from kub_otvet import M, PL, PROP, EDGE, x_
FORM = [w.split() for w in "Маша Маше Маши|Петя Пете Пети|Коля Коле Коли|Оля Оле Оли|Дима Диме Димы|Аня Ане Ани|Лена Лене Лены|Вова Вове Вовы".split("|")]; NAMES = [f[0] for f in FORM]; n = 8
# {a} кто бросил, {b} кто получил; цифра = падеж (0 кто, 1 кому, 2 кого)
THROW = ["{a0} кидает мяч {b1}", "{b1} кидает мяч {a0}", "{a0} бросает {b1}", "{a0} отдаёт мяч {b1}", "мяч {b1} бросает {a0}", "потом {a0} пасует {b1}", "{a0} пасует {b1}", "{b0} ловит мяч от {a2}", "{b0} забирает мяч у {a2}",
         "от {a2} мяч летит к {b1}", "у {a2} мяч берёт {b0}", "{b0} получает мяч от {a2}", "{a0} всегда кидает {b1}", "{b1} мяч отдаёт {a0}", "к {b1} мяч летит от {a2}", "мяч от {a2} ловит {b0}"]
BEGIN = ["мяч у {a2}", "сначала мяч у {a2}", "начинает {a0}", "первый мяч у {a2}", "сейчас мяч у {a2}", "игру начинает {a0}"]; ASK = ["у кого останется мяч", "у кого мяч в конце", "кто оставит мяч себе", "где остановится мяч"]
fill = lambda t, a, b=0: t.format(**{f"a{i}": FORM[a][i] for i in range(3)}, **{f"b{i}": FORM[b][i] for i in range(3)})
ALL = [(t, a, b) for t in range(len(THROW)) for a in range(n) for b in range(n) if a != b]; random.Random(8).shuffle(ALL); HID, SHOW = set(ALL[:len(ALL) // 4]), ALL[len(ALL) // 4:]
WORDS = sorted({w for t, a, b in ALL for w in fill(THROW[t], a, b).split()} | {w for t in BEGIN for a in range(n) for w in fill(t, a).split()} | {w for t in ASK for w in t.split()}); WI = {w: i for i, w in enumerate(WORDS)}
D, WP = 40, 6; VEC = torch.nn.functional.normalize(torch.randn(len(WORDS) + 1, D, generator=torch.Generator().manual_seed(2)), dim=1); VEC[-1] = 0
wv = lambda k: torch.exp(1j * k * x_); AX = torch.stack([wv(d - D / 2) for d in range(D)]); PY = torch.stack([wv((p - 2.5) * 8) for p in range(WP)])
WHO = torch.stack([wv((a - 3.5) * 5) for a in range(n)]); TO = torch.stack([wv((b - 3.5) * 4) for b in range(n)]); NOTE, MODE = wv(24.), torch.stack([wv(-34.), wv(34.)])
K = 27; WIN = torch.zeros(K, M, M)        # 0-7 кто бросил, 8-15 кому, 16 'начало', 17 'вопрос' | 18-25 у кого теперь мяч, 26 'стоп'
for i in range(K): y, x = divmod(i, 6); WIN[i, 13 + 18 * y:23 + 18 * y, 13 + 18 * x:23 + 18 * x] = 1
enc = lambda S: torch.tensor([([WI[w] for w in s.split()] + [len(WORDS)] * WP)[:WP] for s in S])

class Cube:
    def __init__(s): s.TH = (torch.randn(PL, M, M) * .05).requires_grad_(); s.A = torch.zeros(5).requires_grad_(); s.g = torch.tensor(0.).requires_grad_()
    def fly(s, u, mode, deg, cam=.03):
        u = (u + s.A[mode].exp() * MODE[mode][None, :, None]) * EDGE / 2
        for i in range(PL): u = torch.fft.ifft2(torch.fft.fft2(u * torch.exp(2j * (s.TH[i] + np.deg2rad(deg) * torch.randn(M, M)))) * PROP) * EDGE
        I = torch.einsum("bij,nij->bn", u.abs() ** 2, WIN); I = I / I.mean(1, keepdim=True); return (I + cam * torch.randn(I.shape)) * s.g.exp()
    def read(s, S, deg=2.): z = s.fly(torch.einsum("bpd,dx,py->byx", VEC[enc(S)] * s.A[2].exp() + 0j, AX, PY), 0, deg); return z[:, :8], z[:, 8:18]
    def step(s, facts, at, deg=2.): return s.fly(s.A[3].exp() * torch.einsum("bij,ix,jy->byx", facts + 0j, WHO, TO) + s.A[4].exp() * torch.einsum("bx,y->byx", WHO[at], NOTE), 1, deg)[:, 18:]

def world(r, L):                                  # цепочка длиной L, затем обманные броски; хотя бы двое не бросают
    p = r.sample(range(n), n); nx = {p[i]: p[i + 1] for i in range(L)}; rest = p[L + 1:]; quiet = r.choice(rest)
    for q in rest:
        if q != quiet and r.random() < .8: nx[q] = r.choice([z for z in range(n) if z != q])
    return nx, p[:L + 1]
def story(r, L):
    nx, path = world(r, L); hid = lambda a, b: [t for t in range(len(THROW)) if (t, a, b) in HID]
    if any(not hid(a, b) for a, b in nx.items()): return story(r, L)
    S = [fill(THROW[r.choice(hid(a, b))], a, b) for a, b in nx.items()] + [fill(r.choice(BEGIN), path[0])]; r.shuffle(S); return S + [r.choice(ASK)], nx, path

def solve(c, S, deg=2.):
    A, B = c.read(S, deg); facts = torch.zeros(1, n, n); at = 0; F = []
    for a, b in zip(A.argmax(1).tolist(), B.argmax(1).tolist()):
        if b < 8: facts[0, a, b] = 1; F.append((a, b))
        elif b == 8: at = a
    path = [at]
    for _ in range(12):
        z = c.step(facts, torch.tensor([path[-1]]), deg)[0].argmax().item()
        if z == 8: return F, path, True
        path.append(z)
    return F, path, False

def job(a):
    seed, steps, th = a; torch.set_num_threads(th); torch.manual_seed(seed); r = random.Random(seed); t = time.time(); c = Cube(); ce = torch.nn.functional.cross_entropy
    opt = torch.optim.Adam([{"params": [c.TH], "lr": .025}, {"params": [c.A, c.g], "lr": .02}]); sch = torch.optim.lr_scheduler.OneCycleLR(opt, [.04, .03], total_steps=steps)
    for q in range(steps):
        S, Y = [], []
        for _ in range(64):
            v = r.random()
            if v < .78: j, x, y = r.choice(SHOW); S.append(fill(THROW[j], x, y)); Y.append((x, y))
            elif v < .95: x = r.randrange(n); S.append(fill(r.choice(BEGIN), x)); Y.append((x, 8))
            else: S.append(r.choice(ASK)); Y.append((-100, 9))
        A, B = c.read(S); Y = torch.tensor(Y); L1 = ce(A, Y[:, 0]) + ce(B, Y[:, 1])
        fa, at, nxt = torch.zeros(64, n, n), [], []
        for i in range(64):
            nx, path = world(r, r.randint(1, 5)); x = r.choice(path) if r.random() < .7 else r.randrange(n)
            for u, w in nx.items(): fa[i, u, w] = 1
            at.append(x); nxt.append(nx.get(x, 8))
        L2 = ce(c.step(fa, torch.tensor(at)), torch.tensor(nxt)); L = L1 + L2; opt.zero_grad(); L.backward(); opt.step(); sch.step(); assert torch.isfinite(L)
        if (q + 1) % max(1, steps // 5) == 0: print(f"куб {seed}: сделано {100 * (q + 1) // steps}%, {time.time() - t:.0f} с, ошибка чтения {L1.item():.2f}, шага {L2.item():.2f}", flush=True)
    o = {}; R = random.Random(77)
    with torch.no_grad():
        H = sorted(HID); A, B = zip(*[c.read([fill(THROW[j], x, y) for j, x, y in H[i:i + 64]]) for i in range(0, len(H), 64)]); A, B = torch.cat(A).argmax(1).tolist(), torch.cat(B).argmax(1).tolist()
        o["прочитал новое предложение верно"] = round(np.mean([(p, q) == (x, y) for p, q, (_, x, y) in zip(A, B, H)]), 3); ex = []; guess = []
        for L in range(1, 6):
            ok = []; 
            for _ in range(80 if steps > 100 else 4):
                S, nx, path = story(R, L); F, got, stop = solve(c, S); ok.append((stop and got[-1] == path[-1], stop and got == path)); guess.append(1 / (n - len(nx)))
                if L in (3, 5) and len(ex) < 6: ex.append({"задача": ". ".join(s[0].upper() + s[1:] for s in S) + "?", "мысли куба": [NAMES[i] for i in got] + (["стоп"] if stop else []), "верный путь": [NAMES[i] for i in path]})
            o[f"цепочка {L}: ответ верный"], o[f"цепочка {L}: весь путь верный"] = [round(float(v), 3) for v in np.mean(ok, 0)]
        T = [story(R, 4) for _ in range(80 if steps > 100 else 4)]; o["цепочка 4, поворот 5°"] = round(float(np.mean([(lambda s: s[2] and s[1][-1] == p[-1])(solve(c, S, 5.)) for S, _, p in T])), 3)
        o["угадать среди тех, кто не бросает"] = round(float(np.mean(guess)), 3); o["примеры"] = ex
    if steps > 100: np.savez(OUT / f"kub_zadacha_{seed}.npz", ugly=c.TH.detach().numpy().astype(np.float16), a=c.A.detach().numpy(), g=c.g.item())
    return {"зерно": seed, "точек": c.TH.numel(), **o, "секунд": round(time.time() - t)}

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); st, th = int(sys.argv[1]), int(sys.argv[2]); print("слов", len(WORDS), "| предложений в уроках", len(SHOW), "спрятано", len(HID), "| самое длинное", max(len(fill(t, 0, 1).split()) for t in THROW + BEGIN), flush=True)
    with ProcessPoolExecutor(2) as ex: R = list(ex.map(job, [(0, st, th), (1, st, th)]))
    for r in R: print(json.dumps(r, ensure_ascii=False))
    if st > 100: (OUT / "itog_zadacha.json").write_text(json.dumps(R, ensure_ascii=False, indent=1), "utf-8")
