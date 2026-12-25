"""Сколько весов честно влезает в куб 5 см: перебор раскладок с настоящими углами (nastoyashchij_ugol.run), ответов на вспышку не больше 196608 (самая широкая матрица сети), путаница не больше 12%, вспышек при записи не больше 10 млн (или третий аргумент)."""
import sys, os, json, inspect, nastoyashchij_ugol as G
from concurrent.futures import ProcessPoolExecutor
s = inspect.getsource(G.run)
a, b = "no = N * noy\n", 'if best is None or v["путаница_проц"] < best["путаница_проц"]'
assert a in s and b in s
s = s.replace("def run(a)", "def run2(a)").replace(a, "Nx = min(N, max(1, 196608 // max(noy, 1))); no = Nx * noy\n").replace("r.integers(N) + .5", "r.integers(Nx) + .5 + (N - Nx) // 2").replace("okx = (jx >= 0) & (jx < N)", "okx = (jx >= (N - Nx) // 2) & (jx < (N - Nx) // 2 + Nx)").replace("range(160)", "range(60)")
s = s.replace(b, 'if v["вспышек_млн"] <= 10 and (best is None or v["путаница_проц"] < best["путаница_проц"])'); s = s.replace("W / 16 /", "W / C /").replace("round(16 *", "round(C *")
KUB = float(os.environ.get('KUB', .05)); K = float(sys.argv[2]) * 1e-3 if len(sys.argv) > 2 else .0125   # сторона клетки, м (с сильной линзой пятно меньше: половина экрана 76 мм / M)
G.D, G.w, G.res, G.C = K, K / 2, G.lam / K, (KUB / K) ** 2; MF = sys.argv[3] if len(sys.argv) > 3 else "10"; s = s.replace("<= 10 and", "<= " + MF + " and")
exec(s, G.__dict__)
def go(a): return G.run2(a)
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); m = float(sys.argv[1]); VESA = [float(x) for x in os.environ['VESA'].split(',')] if 'VESA' in os.environ else None; J = [(m, T, W) for W in VESA or ((3e7, 1e8, 3e8, 1e9, 3e9, 6e9, 15e9, 30e9, 60e9) if len(sys.argv) < 3 else (15e9, 30e9, 60e9)) for T in (4e-4, 1e-3, 3e-3, 1e-2, 5e-2)]
    with ProcessPoolExecutor(2) as ex: R = [r for r in ex.map(go, J) if r.get("путаница_проц") is not None]
    out = []
    for W in sorted({r["млрд"] for r in R}):
        v = min((r for r in R if r["млрд"] == W), key=lambda r: r["путаница_проц"]); out.append(v); print(*v.values())
    json.dump(out, open(f"itog_skolko_vlezet_{'_'.join(sys.argv[1:])}{'' if KUB == .05 else '_kub%g' % (KUB * 1e3)}.json", "w", encoding="utf8"), ensure_ascii=False, indent=1)
