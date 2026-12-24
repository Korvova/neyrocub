"""Куб под фотополимерный принтер: ОДНА пластинка 256x256, точка 100 мкм (25,6 мм), сразу за ней линза f=200 мм, камера в её фокусе.
В фокусе линзы свет = преобразование Фурье поля; точка картины там 0.65 мкм*200/25.6 = 5 мкм. Расстояния в метры не нужны.
Печать: высота ступеньками (уровней на волну) + случайная ошибка каждой точки. 'прививка' = эта ошибка есть и при учёбе."""
import json, sys, time, random
from concurrent.futures import ProcessPoolExecutor
import numpy as np, torch
import kub_sdvig as sd
from kub_sdvig import *
m = 256; f_ = (torch.arange(m) - m // 2) / m; SINC = torch.sinc(f_)[:, None] * torch.sinc(f_)[None]; W2 = torch.zeros(K, m, m); W2[:, 64:192, 64:192] = WIN
class Lens(sd.Sd):
    def __init__(s, err): super().__init__(1, 1, 1); s.err = err; s.TH = (torch.rand(1, m, m) * np.pi).requires_grad_(); e = torch.exp(-((torch.arange(m) - m / 2 + .5).abs() / 122) ** 20); s.E = e[:, None] * e[None]
    def fly(s, u, mode, deg, cam=.03):
        u = (u + s.A[mode].exp() * MODE[mode][None, :, None]).repeat_interleave(2, 1).repeat_interleave(2, 2) * s.E
        u = torch.fft.fftshift(torch.fft.fft2(u * torch.exp(2j * (s.TH[0] + np.pi * s.err * torch.randn(m, m)))), dim=(1, 2)) * SINC / m
        I = torch.einsum("bij,nij->bn", u.abs() ** 2, W2); I = I / I.mean(1, keepdim=True); return (I + cam * torch.randn(I.shape)) * s.g.exp()
def job3(a):
    err, seed, steps, th, q_ = a; torch.set_num_threads(th); torch.manual_seed(seed); random.seed(seed); r = random.Random(seed); t = time.time(); c = Lens(err)
    opt = torch.optim.Adam([{"params": [c.TH], "lr": .025}, {"params": [c.A, c.g], "lr": .02}]); sch = torch.optim.lr_scheduler.OneCycleLR(opt, [.04, .03], total_steps=steps)
    for q in range(steps):
        L = loss(c, r); opt.zero_grad(); L.backward(); opt.step(); sch.step(); assert torch.isfinite(L)
        if (q + 1) % max(1, steps // 4) == 0: print(f"ошибка печати {err}, зерно {seed}: сделано {100 * (q + 1) // steps}%, {time.time() - t:.0f} с, ошибка {L.item():.2f}", flush=True)
    o = {"прививка, доля волны": err, "зерно": seed}; H = sorted(HID); T = c.TH.detach()
    if steps > 100: np.savez(OUT / f"kub_printer_{err}_{seed}.npz", ugly=T.numpy().astype(np.float16), a=c.A.detach().numpy(), g=c.g.item())
    with torch.no_grad():
        for lv, er in ((0, 0), (8, 0), (6, 0), (4, 0), (6, .05), (6, .1)):
            torch.manual_seed(5); R = random.Random(77); ph = T / np.pi; ph = torch.round(ph * lv) / lv if lv else ph; c.TH = (ph + er * torch.randn(ph.shape)) * np.pi; c.err = 0
            ok = []
            for i in range(0, len(H), 64): A, B = c.read([fill(THROW[j], x, y) for j, x, y in H[i:i + 64]]); ok += [(p, q) == (x, y) for p, q, (_, x, y) in zip(A.argmax(1).tolist(), B.argmax(1).tolist(), H[i:i + 64])]
            o[f"{lv or 'плавно'} ступенек, ошибка {er}"] = {"чтение": round(float(np.mean(ok)), 3), "задачи": exam(c, q_, R)}
    return {**o, "секунд": round(time.time() - t)}
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); st, th = int(sys.argv[1]), int(sys.argv[2])
    with ProcessPoolExecutor(4) as ex: R = list(ex.map(job3, [(e, s, st, th, 100 if st > 100 else 2) for e in (0., .06) for s in (0, 1)]))
    for r in R: print(json.dumps(r, ensure_ascii=False))
    if st > 100: (OUT / "itog_printer.json").write_text(json.dumps(R, ensure_ascii=False, indent=1), "utf-8")
