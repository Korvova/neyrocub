"""Куб на 'волновой' записи: буква = шаг линий, место буквы = наклон линий, все 12 букв наложены в ОДНУ голограмму.
Сравнение с прошлой записью (у каждой буквы свой квадратик на экране) и с тремя цветами в одном и том же кубе.
Текст и проверка те же, что в model_teksta.py (новые предложения)."""
import json, sys, time
from concurrent.futures import ProcessPoolExecutor
import numpy as np, torch
from model_kuba import M, PX, F2, EDGE, OUT
from model_teksta import corpus, ctx, WIN, ABC, N, C, ID
LAM = (.65, .53, .45); GAP = 25e-3
PROPS = [torch.exp(-1j * np.pi * l * 1e-6 / 1.5 * GAP * F2).to(torch.complex64) for l in LAM]
xx = torch.arange(M) / M * 2 * np.pi
KX = torch.exp(1j * (torch.arange(N) - N // 2)[:, None] * xx[None])            # шаг линий буквы
KY = torch.exp(1j * ((torch.arange(C) - C / 2 + .5) * 3)[:, None] * xx[None])   # наклон = место

def screen(kind, E, A, X, c):
    if kind == "квадратики":
        s = E[X].reshape(-1, 3, 4, 7, 7).permute(0, 1, 3, 2, 4).reshape(-1, 21, 28).repeat_interleave(2, 1).repeat_interleave(2, 2)
        return EDGE * torch.exp(1j * torch.nn.functional.pad(s, (4, 4, 11, 11)) * LAM[0] / LAM[c])
    a = torch.exp(A[c, :, 0] + 1j * A[c, :, 1])[X]                               # яркость и сдвиг линий буквы
    return EDGE * torch.einsum("bpx,py->byx", a[..., None] * KX[X], KY) / C ** .5

def forward(kind, col, P, E, A, G, X, cam=0., ph=None):
    out = 0
    for c in range(col):
        u = screen(kind, E, A, X, c)
        for i in range(len(P)):
            p = P[i] if ph is None else P[i] + ph[i]
            u = torch.fft.ifft2(torch.fft.fft2(u * torch.exp(1j * p * LAM[0] / LAM[c])) * PROPS[c]) * EDGE
        I = torch.einsum("bij,nij->bn", u.abs() ** 2, WIN); I = I / I.mean(1, keepdim=True)
        out = out + G[c] * (I + cam * torch.randn(I.shape) if cam else I)
    return out

def job(a):
    kind, col, pl, seed, steps = a; torch.set_num_threads(1); torch.manual_seed(seed); T, V, _ = corpus(); t = time.time()
    P = (torch.randn(pl, M, M) * .1).requires_grad_(); E = (torch.rand(N, 7, 7) * 6.28).requires_grad_(); A = torch.zeros(3, N, 2).requires_grad_()
    G = torch.tensor([1., .6, -.6]).requires_grad_(); f = lambda X, **k: forward(kind, col, P, E, A, G, X, **k)
    opt = torch.optim.Adam([{"params": [P, E], "lr": .05}, {"params": [A, G], "lr": .02}]); sch = torch.optim.lr_scheduler.OneCycleLR(opt, [.08, .03], total_steps=steps)
    for _ in range(steps):
        X, y = ctx(T, torch.randint(len(T) - C, (64,))); L = torch.nn.functional.cross_entropy(f(X, cam=.03), y); opt.zero_grad(); L.backward(); opt.step(); sch.step()
    with torch.no_grad():
        X, y = ctx(V, torch.randperm(len(V) - C)[:2000]); acc = lambda **k: round(torch.cat([f(q, cam=.03, **k) for q in X.split(250)]).argmax(1).eq(y).float().mean().item(), 3)
        r = {"угадано": acc(), "ошибка 3%": acc(ph=2 * np.pi * .03 * torch.randn(pl, M, M)), "ошибка 5%": acc(ph=2 * np.pi * .05 * torch.randn(pl, M, M))}
        x = [ID[c] for c in "жил добрый к"]
        for _ in range(130): x.append(torch.multinomial(torch.softmax(f(torch.tensor([x[-C:]]))[0] * 1.5, 0), 1).item())
    return kind, col, pl, seed, {**r, "текст": "".join(ABC[i] for i in x), "секунд": round(time.time() - t)}

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); st = int(sys.argv[1])
    J = [("линии", 3, 8, 0), ("линии", 1, 8, 0), ("линии", 3, 2, 0), ("квадратики", 3, 2, 0), ("линии", 3, 2, 1), ("квадратики", 3, 2, 1),
         ("линии", 1, 2, 0), ("квадратики", 1, 2, 0), ("линии", 1, 2, 1), ("квадратики", 1, 2, 1)]
    with ProcessPoolExecutor(6) as ex:
        res = list(ex.map(job, [(*j, st) for j in J]))
    for q in res: print(*q)
    if st > 100: (OUT / "itog_linij.json").write_text(json.dumps([dict(запись=a, цветов=b, пластинок=c, зерно=d, **o) for a, b, c, d, o in res], ensure_ascii=False, indent=1), "utf-8")
