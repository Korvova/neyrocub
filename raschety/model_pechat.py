"""Печатный вариант: чёрная пластина, в каждой клетке квадратное окошко.
Больше окошко -> больше вес. Сравнение фотополимерного и обычного принтера."""
import json, sys
import numpy as np
import model_stekla as G

THICK, H, PD_SEED = 0.8, G.H, 20
PRN = {  # клетка, перемычка, мин. окошко, ошибка размера (мм) - допущения
    "фотополимерный": dict(cell=1.75, wall=.15, mn=.10, err=.03),
    "обычный FDM":    dict(cell=2.50, wall=.40, mn=.30, err=.10),
}

def plate(T, p, rng, comp=True):
    c = p["cell"]; pos = (np.arange(8) - 3.5) * c
    Y, X = np.meshgrid(pos, pos, indexing="ij"); X, Y = X.ravel(), Y.ravel()
    sx, sy = THICK * abs(X) / H, THICK * abs(Y) / H       # тень от толщины
    cos4 = (H**2 / (H**2 + X**2 + Y**2)) ** 2
    w = np.sqrt(T / cos4) * c + (sx + sy) / 2             # размер окошка
    w = np.clip(np.round(w, 2), 0, c - p["wall"]); w[w < p["mn"]] = 0
    e = lambda: rng.normal(0, p["err"], w.shape) * (w > 0)
    wx, wy = w + e(), w + e()
    return np.clip(wx - sx, 0, c) * np.clip(wy - sy, 0, c) / c**2 * cos4, w

def main():
    Xa, ya, Xb, yb = G.data(); G.TMIN = 0.0; res = {}
    T0, b0 = G.train(Xa, ya)
    for name, p in PRN.items():
        k = ((p["cell"] - p["wall"]) / p["cell"]) ** 2 * .9
        r = {}
        def many(sh=0, bias=0.0, **kw):
            a = []
            for i in range(20):
                rng = np.random.default_rng(i); W, _ = plate(T0 * k, {**p}, rng)
                for j in range(6):
                    an = rng.uniform(0, 2*np.pi); s = sh * G.CELL / p["cell"]
                    z = G.measure(W, b0 * k, Xb, yb, rng, s*np.cos(an), s*np.sin(an), **kw)
                    a.append((z.argmax(1) == yb).mean())
            return float(np.mean(a)), float(np.min(a)), float(np.max(a))
        r["датчики подстроены"] = many()
        r["+ сдвиг 0,5 мм"] = many(sh=.5)
        r["+ сдвиг 1 мм"] = many(sh=1.)
        r["всё сразу: 0,5 мм, 3%, шум x3, гамма 1,15"] = many(sh=.5, gain=.03, noise=.003, gamma=1.15)
        r["узор, мм"] = 8 * p["cell"]
        res[name] = r
        np.savez(G.OUT / f"okoshki_{'foto' if 'фото' in name else 'fdm'}.npz",
                 w=plate(T0 * k, p, np.random.default_rng(0))[1], b=b0 * k, cell=p["cell"])
    (G.OUT / "itog_pechat.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), "utf-8")
    print(json.dumps(res, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); main()
