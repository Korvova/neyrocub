"""Модель "сигория": стекло с лазерными точками узнаёт рукописные цифры.

Экран телефона показывает цифру 8x8 двадцать раз -> свет идёт сквозь 20 узоров
(10 "за" и 10 "против") -> 20 фотодиодов -> ESP32 вычитает пары и берёт максимум.
Размеры в мм. Непрозрачность трещинки и шумы - допущения, см. константы.
"""
import json, sys
from pathlib import Path
import numpy as np, torch
from sklearn.datasets import load_digits
from sklearn.linear_model import LogisticRegression

OUT = Path(__file__).parent
N, CELL = 8, 1.75            # клеток на сторону, размер клетки
SIDE = N * CELL              # узор 14 мм
DOT, PITCH = 0.10, 0.125     # точка и шаг точек
LAYERS, GAP = 4, 0.6         # слоёв точек по глубине и расстояние между ними
OPAC = 0.70                  # ДОПУЩЕНИЕ: сколько света отнимает одна трещинка
D0, H = 3.0, 40.0            # экран -> первый слой, экран -> фотодиод
PD = 3.0                     # сторона фотодиода
SITES = round(CELL / PITCH)  # мест под точки на сторону клетки
FILL = np.pi / 4 * (DOT / PITCH) ** 2
TMIN = (1 - FILL * OPAC) ** LAYERS

def data():
    d = load_digits()
    X, y = d.data / 16.0, d.target
    # без перемешивания: в конце набора другие люди, проверка честнее
    return X[:1200], y[:1200], X[1200:], y[1200:]

def shift(X, dx, dy):
    """Сдвиг картинки на dx,dy мм (билинейно, снаружи чёрный)."""
    sx, sy = dx / CELL, dy / CELL
    P = np.pad(X.reshape(-1, N, N), ((0, 0), (2, 2), (2, 2)))
    fx, fy = int(np.floor(sx)), int(np.floor(sy)); ax, ay = sx - fx, sy - fy
    r = lambda a, b: np.roll(P, (a, b), (1, 2))
    Q = ((1-ay)*(1-ax)*r(fy, fx) + (1-ay)*ax*r(fy, fx+1)
         + ay*(1-ax)*r(fy+1, fx) + ay*ax*r(fy+1, fx+1))
    return Q[:, 2:-2, 2:-2].reshape(len(X), -1)

def train(X, y, epochs=1500, seed=0):
    torch.manual_seed(seed); rng = np.random.default_rng(seed)
    p = torch.zeros(20, N * N).normal_(0, .1).requires_grad_()
    b = torch.zeros(10, requires_grad=True); g = torch.tensor(1.0, requires_grad=True)
    opt = torch.optim.Adam([p, b, g], lr=.03); yt = torch.tensor(y)
    for _ in range(epochs):
        Xs = torch.tensor(shift(X, *rng.normal(0, .3, 2)), dtype=torch.float32)
        T = TMIN + (1 - TMIN) * torch.sigmoid(p)
        S = Xs @ T.T / (N * N)
        S = S * (1 + .01 * torch.randn(20)) + .001 * torch.randn_like(S)
        z = (S[:, :10] - S[:, 10:] + b * Xs.mean(1, keepdim=True)) * g.exp() * 30
        loss = torch.nn.functional.cross_entropy(z, yt) + 1e-4 * (p ** 2).sum() / 64
        opt.zero_grad(); loss.backward(); opt.step()
    return (TMIN + (1 - TMIN) * torch.sigmoid(p)).detach().numpy(), b.detach().numpy()

def dots_for(T):
    """Сколько точек в клетке нужно на один слой для пропускания T."""
    per_layer = (1 - T ** (1 / LAYERS)) / (FILL * OPAC)
    return np.clip(np.rint(per_layer * SITES ** 2), 0, SITES ** 2).astype(int)

R = 0.025                    # шаг растра
def render(T, rng, miss=.03, jit=.01):
    """Растр 20 узоров x слои: реальные круглые точки, часть не пробилась."""
    M = round(SIDE / R); n = dots_for(T); total = 0
    img = np.ones((20, LAYERS, M, M), np.float32)
    k = int(np.ceil(DOT / R)); o = np.arange(-k, k + 1)
    for q in range(20):
        for l in range(LAYERS):
            pts = []
            for c in range(N * N):
                s = rng.choice(SITES ** 2, n[q, c], replace=False)
                s = s[rng.random(len(s)) > miss]
                cy, cx = divmod(c, N)
                pts.append(np.c_[(s // SITES + .5) * PITCH + cy * CELL,
                                 (s % SITES + .5) * PITCH + cx * CELL])
            pts = np.concatenate(pts); total += len(pts)
            pts = pts + rng.normal(0, jit, pts.shape)
            op = np.clip(rng.normal(OPAC, .1, len(pts)), .2, 1)
            iy, ix = np.floor(pts / R).astype(int).T
            for dy in o:
                for dx in o:
                    yy, xx = iy + dy, ix + dx
                    ins = np.hypot((yy + .5) * R - pts[:, 0], (xx + .5) * R - pts[:, 1]) <= DOT / 2
                    ins &= (yy >= 0) & (yy < M) & (xx >= 0) & (xx < M)
                    np.minimum.at(img[q, l], (yy[ins], xx[ins]), (1 - op[ins]).astype(np.float32))
    return img, total

def optics(img):
    """Лучи экран -> точки -> фотодиод. Возвращает матрицу 20 x 64."""
    M = img.shape[-1]; c = (np.arange(M) + .5) * R - SIDE / 2
    Y, X = np.meshgrid(c, c, indexing="ij"); W = np.zeros((20, N * N)); norm = 0
    pdp = np.array([-1, 0, 1]) * PD / 3
    for py in pdp:
        for px in pdp:
            cos4 = (H**2 / (H**2 + (X - px)**2 + (Y - py)**2)) ** 2
            T = np.ones((20, M, M), np.float32)
            for l in range(LAYERS):
                d = D0 + l * GAP; k = d / (H - d)
                T *= np.roll(img[:, l], (-round(py * k / R), -round(px * k / R)), (1, 2))
            m = M // N
            W += (T * cos4).reshape(20, N, m, N, m).mean((2, 4)).reshape(20, -1); norm += 1
    return W / norm

def measure(W, b, X, y, rng, dx=0, dy=0, gain=.01, noise=.001, gamma=1.0, leak=.0):
    Xs = np.clip(shift(X, dx, dy), 0, 1) ** gamma
    S = Xs @ W.T / (N * N)
    S = S * (1 + rng.normal(0, gain, 20)) + rng.normal(0, noise, S.shape) + leak
    S = np.round(S * 4095) / 4095
    tot = Xs.mean(1, keepdims=True)
    return S[:, :10] - S[:, 10:] + b * tot

def main():
    Xa, ya, Xb, yb = data(); r = {}
    r["идеальные веса на компьютере"] = LogisticRegression(max_iter=5000).fit(Xa, ya).score(Xb, yb)
    T, b = train(Xa, ya)
    z = Xb @ (T[:10] - T[10:]).T / 64 + b * Xb.mean(1, keepdims=True)
    r["узоры без точек, без шума"] = (z.argmax(1) == yb).mean()
    Ws, tot = [], 0
    for s in range(6):                       # шесть разных "отлитых" стёкол
        img, tot = render(T, np.random.default_rng(100 + s)); Ws.append(optics(img))
        if s == 0: first = img
    def many(**k):
        a = []
        for i, W in enumerate(Ws):
            for j in range(20):
                rng = np.random.default_rng(1000 * i + j); kk = dict(k)
                sh = kk.pop("sh", 0); an = rng.uniform(0, 2 * np.pi)
                z = measure(W, b, Xb, yb, rng, sh * np.cos(an), sh * np.sin(an), **kk)
                a.append((z.argmax(1) == yb).mean())
        return float(np.mean(a)), float(np.min(a)), float(np.max(a))
    r["точки 0,1 мм, датчики подстроены"] = many()
    r["+ сдвиг телефона 0,3 мм"] = many(sh=.3)
    r["+ сдвиг телефона 0,5 мм"] = many(sh=.5)
    r["+ сдвиг телефона 1 мм"] = many(sh=1.)
    r["+ сдвиг телефона 2 мм"] = many(sh=2.)
    r["датчики без подстройки, разброс 5%"] = many(gain=.05)
    r["шум датчиков в 5 раз больше"] = many(noise=.005)
    r["яркость экрана искажена, гамма 1,3"] = many(gamma=1.3)
    r["всё сразу: 0,5 мм, 3%, шум x3, гамма 1,15"] = many(sh=.5, gain=.03, noise=.003, gamma=1.15)
    info = dict(TMIN=float(TMIN), точек=int(tot), проверочных_цифр=len(yb))
    (OUT / "itog.json").write_text(json.dumps({"info": info, "r": r}, ensure_ascii=False, indent=1), "utf-8")
    np.savez_compressed(OUT / "steklo.npz", T=T, b=b, W=Ws[0], img0=first[:, 0])
    print(info); [print(k, v) for k, v in r.items()]

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); main()
