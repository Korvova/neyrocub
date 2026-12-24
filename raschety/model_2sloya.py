"""Две печатные пластины (обычный FDM) и слой светящихся вкрапинок между ними.
Вкрапинка: два фототранзистора ("за" и "против") + светодиод.
Свет = clip(усиление * (за - против) - порог, 0, 1).
Допущения: ошибка окошка 0,1 мм, разброс вкрапинок и засветка соседей - в ERR."""
import json, sys
import numpy as np, torch
import model_stekla as G
from sklearn.neural_network import MLPClassifier

C, TMAX, MINW, E = 2.5, .635, .30, .10
F = torch.nn.functional
OK_  = dict(sh=.0, gain=.01, noise=.001, led=.03, thr=.01, cross=.01, gamma=1.0)
BAD = dict(sh=.5, gain=.03, noise=.003, led=.10, thr=.03, cross=.03, gamma=1.15)

def holes(T, g, on=True):
    w = T.clamp(1e-6).sqrt() * C
    if on: w = torch.where(w < MINW, torch.zeros_like(w), w)
    e = lambda: torch.randn(w.shape, generator=g) * E * (w > 0)
    return (w + e()).clamp(0, C) * (w + e()).clamp(0, C) / C**2

def forward(P, X, g, e, hard=False):
    n = lambda *s: torch.randn(*s, generator=g)
    T = [holes(TMAX * torch.sigmoid(p), g, hard) for p in P["w"]]
    def read(W, A, scale):
        S = A @ W.T / scale
        S = S * (1 + e["gain"] * n(W.shape[0])) + e["noise"] * n(*S.shape)
        k = W.shape[0] // 2
        return S[:, :k] - S[:, k:]
    a = read(T[0], X, 64)
    if len(T) == 1:
        return (a + P["b"][0] * X.mean(1, keepdim=True)) * P["g"].exp() * 30
    k = a.shape[1]
    G1 = 40 * torch.sigmoid(P["k"])                       # усиление не больше 40
    h = G1 * (1 + e["led"] * n(k)) * a - P["b"][0] + e["thr"] * n(k)
    h = h.clamp(0, 1) if hard else F.leaky_relu(h, .02) - F.leaky_relu(h - 1, .02).clamp(min=0) * .98
    h = (1 - e["cross"]) * h + e["cross"] * h.mean(1, keepdim=True)
    return (read(T[1], h, k) + P["b"][1]) * P["g"].exp() * 30

def train(X, y, hid, seed, epochs=3000):
    torch.manual_seed(seed); g = torch.Generator().manual_seed(seed); rng = np.random.default_rng(seed)
    dims = [(2*hid, 64), (20, hid)] if hid else [(20, 64)]
    P = {"w": [torch.randn(*d).mul(.5).requires_grad_() for d in dims],
         "b": [torch.zeros(hid or 10, requires_grad=True), torch.zeros(10, requires_grad=True)],
         "g": torch.tensor(0., requires_grad=True), "k": torch.zeros(hid or 1, requires_grad=True)}
    opt = torch.optim.Adam(P["w"] + P["b"] + [P["g"], P["k"]], lr=.02)
    sch = torch.optim.lr_scheduler.CosineAnnealingLR(opt, epochs); yt = torch.tensor(y)
    e = dict(gain=.02, noise=.002, led=.05, thr=.02, cross=.02)
    for _ in range(epochs):
        Xs = torch.tensor(G.shift(X, *(rng.normal(0, .3, 2) * G.CELL / C)), dtype=torch.float32)
        loss = F.cross_entropy(forward(P, Xs, g, e), yt, label_smoothing=.05)
        opt.zero_grad(); loss.backward(); opt.step(); sch.step()
    return P

@torch.no_grad()
def test(P, X, y, e, n=60):
    a = []
    for i in range(n):
        rng = np.random.default_rng(i); g = torch.Generator().manual_seed(i); an = rng.uniform(0, 2*np.pi)
        s = e["sh"] * G.CELL / C
        Xs = np.clip(G.shift(X, s*np.cos(an), s*np.sin(an)), 0, 1) ** e["gamma"]
        a.append((forward(P, torch.tensor(Xs, dtype=torch.float32), g, e, True).argmax(1).numpy() == y).mean())
    return np.array(a)

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    Xa, ya, Xb, yb = G.data(); res = {}
    for hid in (0, 8, 16, 32):
        ok, bad = [], []
        for seed in range(5):
            P = train(Xa, ya, hid, seed); ok.append(test(P, Xb, yb, OK_)); bad.append(test(P, Xb, yb, BAD))
            if hid == 16 and seed == 0:
                np.savez(G.OUT/"dva_sloya_16.npz", w1=P["w"][0].detach(), w2=P["w"][1].detach(),
                         b1=P["b"][0].detach(), b2=P["b"][1].detach(), k=P["k"].detach())
        r = {n: dict(среднее=float(np.mean(v)), худшее=float(np.min(v)), лучшее=float(np.max(v)),
                     по_обучениям=[round(float(x.mean()), 3) for x in v]) for n, v in (("хорошие", ok), ("все помехи", bad))}
        res[f"вкрапинок {hid}"] = r; print(hid, json.dumps(r, ensure_ascii=False), flush=True)
    m = [MLPClassifier((16,), max_iter=3000, random_state=s).fit(Xa, ya).score(Xb, yb) for s in range(5)]
    res["компьютерная сеть с 16 нейронами"] = float(np.mean(m)); print("MLP16", np.mean(m))
    (G.OUT/"itog_2sloya.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), "utf-8")
