"""Один лист фотовывода + линзочки + камера: сколько точности остаётся.
Вес = клетка 4x4 чёрных точек по 10 мкм. Веса настоящие (F5-TTS, трансформер).
Ошибка = |ответ листа - точный ответ| / размах ответа. Для сравнения Q4/Q3/Q2."""
import glob, json, os, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np, torch

OUT = Path(__file__).parent
NI, ROWS, SUB, DOT = 64, 32, 3, 10.0        # 64x64 входов, строк, растр, точка мкм
CP = 4 * SUB; M = NI * CP; PX = DOT / SUB
SRC = 28.0                                  # пятно от одного огонька на плёнке, мкм
BAYER = np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])

def weights():
    from safetensors import safe_open
    f = glob.glob(os.path.expanduser("~/.cache/huggingface/hub/models--Misha24-10*/snapshots/*/F5TTS_v1_Base_v2/*.safetensors"))[0]
    out = []
    with safe_open(f, "pt") as s:
        ks = sorted(k for k in s.keys() if "transformer_blocks" in k and "ff" in k and k.endswith("weight") and len(s.get_slice(k).get_shape()) == 2)
        ks = [k for k in ks if s.get_slice(k).get_shape()[1] == 1024]
        for k in ks[:: max(1, len(ks) // 4)][:4]:
            w = s.get_tensor(k).float()[:ROWS]; out.append(w / w.std())
    return torch.cat(out, 1).numpy()        # ROWS x 4096

def kernel(blur, dx=0., dy=0.):
    """Частотный отклик пятна: квадрат SRC, размытый линзой, со сдвигом."""
    fx = torch.fft.rfftfreq(M, PX); fy = torch.fft.fftfreq(M, PX)[:, None]
    c = (CP - 1) / 2 * PX                    # центр клетки
    K = torch.sinc(fx * SRC) * torch.sinc(fy * SRC) * torch.exp(-2 * (np.pi * blur) ** 2 * (fx**2 + fy**2))
    return K * torch.exp(2j * np.pi * (fx * (c + dx) + fy * (c + dy)))

CLS = np.array([[0,1,1,0],[1,2,2,1],[1,2,2,1],[0,1,1,0]])   # угол, край, середина
ORD = np.array([[0,0,4,1],[6,0,1,2],[3,2,3,7],[2,5,1,3]])    # порядок внутри класса

def lut(K):
    """Вклад точек каждого класса и таблица: нужное пропускание -> сколько каких точек."""
    w = []
    for c in range(3):
        F = torch.zeros(1, NI * 4, NI * 4); F[0, :4, :4] = torch.tensor(CLS == c).float()
        w.append(float(raster(F, K)[0, 0]) / int((CLS == c).sum()))
    n = np.stack(np.meshgrid(np.arange(5), np.arange(9), np.arange(5), indexing="ij"), -1).reshape(-1, 3)
    t = n @ np.array(w); i = np.argsort(t)
    return torch.tensor(t[i], dtype=torch.float32), torch.tensor(n[i])

def raster(F, K):
    F = F.repeat_interleave(SUB, 1).repeat_interleave(SUB, 2)
    A = torch.fft.irfft2(torch.fft.rfft2(F) * K, s=(M, M))
    return A[:, ::CP, ::CP].reshape(-1, NI * NI)

def dots(D, L):
    t, n = L; j = torch.searchsorted(t, D.contiguous()).clamp(1, len(t) - 1)
    j = j - ((D - t[j - 1]) < (t[j] - D)).long()
    q = n[j].reshape(-1, NI, 1, NI, 1, 3)
    k = q[..., torch.tensor([0, 1, 2])].expand(-1, NI, 4, NI, 4, 3)
    c = torch.tensor(CLS)[None, None, :, None, :].expand(k.shape[:-1])
    return (torch.tensor(ORD)[None, None, :, None, :] < k.gather(-1, c[..., None])[..., 0]).float().reshape(-1, NI * 4, NI * 4)

def make(T, blur, shift, rough, comp, g):
    K0 = kernel(blur); L = lut(K0); D = T.clone(); best = None
    for _ in range(6 if comp else 1):        # учитываем известное размытие заранее
        F = dots(D, L); e = T - raster(F, K0); q = float((e ** 2).mean())
        if best is None or q < best[0]: best = (q, F)
        D = (D + .6 * e).clamp(-.3, 1.3)
    F = best[1]
    if rough: F = (F * (1 + rough * torch.randn(F.shape, generator=g))).clamp(0, 1.3)
    return raster(F, kernel(blur, shift * .8, shift * .6))

def run(a):
    name, blur, shift, rough, cam, full, two, comp, s = a
    torch.set_num_threads(1); g = torch.Generator().manual_seed(1); rng = np.random.default_rng(1)
    W = torch.tensor(weights()); x = torch.tensor(rng.standard_t(5, (4096, 256)), dtype=torch.float32)
    y = W @ x                        # веса больше 4 сигм обрезаем
    if two: parts = [make((q / s).clamp(0, 1), blur, shift, rough, comp, g) for q in (W, -W)]
    else:   parts = [make((.5 + W / s / 2).clamp(0, 1), blur, shift, rough, comp, g)]
    xs = [torch.clamp(x, 0), torch.clamp(-x, 0)]; m = x.abs().amax(0); est = 0
    for sg, v in zip((1, -1), xs):
        v = (v / m * 255).round() / 255
        S = [p @ v for p in parts]; top = max(float(q.max()) for q in S)
        def cam_(q):
            e = q / top * full
            return (e + e.clamp(1).sqrt() * torch.randn(e.shape, generator=g)) * (1 + cam * torch.randn((len(e), 1), generator=g)) / full * top
        R = cam_(S[0]) - (cam_(S[1]) if two else .5 * v.sum(0))
        est = est + sg * R * m
    al = (est * y).sum() / (est * est).sum()
    return name, float((al * est - y).std() / y.std())

def quant(W, bits, block=32):
    w = W.reshape(-1, block); h = 2 ** (bits - 1)
    sc = np.abs(w).max(1, keepdims=True) / (h - .5 if bits > 2 else 1)
    return (np.clip(np.round(w / sc), -h if bits > 2 else -1, h - 1) * sc).reshape(W.shape)

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); t = time.time()
    # клетка 0,04 мм: как есть. Клетка 0,08 мм (8x8 точек): размытие и сдвиг вдвое меньше относительно клетки
    jobs = [(f"клетка 0,04 мм, запас {q}", 5., 3., .05, .001, 2.5e6, True, True, float(q)) for q in (4, 6, 8)]
    jobs += [(f"клетка 0,08 мм, запас {q}", 2.5, 1.5, .025, .001, 2.5e6, True, True, float(q)) for q in (4, 6, 8, 12)]
    jobs += [("клетка 0,16 мм, запас 8", 1.25, .75, .0125, .001, 2.5e6, True, True, 8.),
             ("клетка 0,08 мм, запас 8, линза 10, сдвиг 5", 5., 2.5, .025, .001, 2.5e6, True, True, 8.),
             ("клетка 0,16 мм, запас 8, линза 20, сдвиг 10", 5., 2.5, .0125, .001, 2.5e6, True, True, 8.),
             ("клетка 0,16 мм, запас 8, камера 0,03%", 1.25, .75, .0125, .0003, 2.5e7, True, True, 8.)]
    with ProcessPoolExecutor(6) as ex: r = dict(ex.map(run, jobs))
    W = weights(); x = np.random.default_rng(1).standard_t(5, (4096, 256)); y = W @ x
    q = {f"обычное сжатие {b} бит": float((quant(W, b) @ x - y).std() / y.std()) for b in (4, 3, 2)}
    (OUT / "itog_lista_krupnee.json").write_text(json.dumps({**r, **q}, ensure_ascii=False, indent=1), "utf-8")
    for k, v in {**r, **q}.items(): print(f"{v*100:6.1f}%  {k}")
    print("секунд", round(time.time() - t))
