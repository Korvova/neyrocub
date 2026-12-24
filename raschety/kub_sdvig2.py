"""Дожимаем 1 и 2 пластинки: дольше учёба и больше точек. up=2: пластинка 256x256 точек по 25 мкм (6,4 мм), экран по-прежнему 128x128 (точка экрана 50 мкм),
отрезки по 100 мм вместо 50, чтобы свет успевал разойтись по вдвое большей пластинке. Сдвиг второй пластинки относительно первой, в точках по 25 мкм."""
import json, sys, time, random
from concurrent.futures import ProcessPoolExecutor
import numpy as np, torch
import kub_sdvig as sd
from kub_sdvig import *
#            имя: пластинок, увеличение, отрезков в зазоре, сдвиг при учёбе, во сколько раз дольше учить
V2 = {"1 пластинка 128, дольше": (1, 1, 4, 0, 2.5), "2 пластинки 128, дольше": (2, 1, 2, 4, 2.5), "1 пластинка 256": (1, 2, 4, 0, 1), "2 пластинки 256": (2, 2, 2, 4, 1)}
class Big(sd.Sd):
    def __init__(s, pl, up, hop):
        super().__init__(pl, 1, hop); m = M * up; s.m, s.up = m, up; s.TH = (torch.randn(pl, m, m) * .05).requires_grad_(); f = torch.fft.fftfreq(m, 25e-6); q = f[:, None] ** 2 + f[None] ** 2
        s.P = torch.exp(-1j * np.pi * .65e-6 / 1.5 * 50e-3 * up * q); e = torch.exp(-((torch.arange(m) - m / 2 + .5).abs() / (61 * up)) ** 20); s.E = e[:, None] * e[None]; s.W = WIN.repeat_interleave(up, 1).repeat_interleave(up, 2)
        if up == 1: assert torch.allclose(s.P, PROP.to(s.P.dtype), atol=1e-3) and torch.allclose(s.E, EDGE, atol=1e-3)
    def fly(s, u, mode, deg, cam=.03):
        u = (u + s.A[mode].exp() * MODE[mode][None, :, None]).repeat_interleave(s.up, 1).repeat_interleave(s.up, 2) * s.E / 2; B = len(u); g = 4 if B == 64 and s.fix is None else 1; S = s.shifts(g)
        for i in range(s.pl):
            T = torch.stack([torch.roll(s.TH[i], S[j][i], (0, 1)) for j in range(g)]).repeat_interleave(B // g, 0); u = u * torch.exp(2j * (T + np.deg2rad(deg) * torch.randn(s.m, s.m)))
            for _ in range(s.hop): u = torch.fft.ifft2(torch.fft.fft2(u) * s.P) * s.E
        I = torch.einsum("bij,nij->bn", u.abs() ** 2, s.W); I = I / I.mean(1, keepdim=True); return (I + cam * torch.randn(I.shape)) * s.g.exp()
def job2(a):
    name, seed, steps, th, m = a; pl, up, hop, s, long = V2[name]; steps = int(steps * long); torch.set_num_threads(th); torch.manual_seed(seed); random.seed(seed); r = random.Random(seed); t = time.time(); c = Big(pl, up, hop)
    opt = torch.optim.Adam([{"params": [c.TH], "lr": .025}, {"params": [c.A, c.g], "lr": .02}]); sch = torch.optim.lr_scheduler.OneCycleLR(opt, [.04, .03], total_steps=steps)
    for q in range(steps):
        c.sh = min(s, int((s + 1) * q / (steps * .4))); L = loss(c, r); opt.zero_grad(); L.backward(); opt.step(); sch.step(); assert torch.isfinite(L)
        if (q + 1) % max(1, steps // 4) == 0: print(f"{name}: сделано {100 * (q + 1) // steps}%, {time.time() - t:.0f} с, ошибка {L.item():.2f}", flush=True)
    o = {"вариант": name, "точек": c.TH.numel(), "проходов": steps}; R = random.Random(77); H = sorted(HID)
    if steps > 100: np.savez(OUT / f"kub_sdvig2_{list(V2).index(name)}.npz", ugly=c.TH.detach().numpy().astype(np.float16), a=c.A.detach().numpy(), g=c.g.item())
    with torch.no_grad():
        c.sh = s; ok = []
        for i in range(0, 192, 64): A, B = c.read([fill(THROW[j], x, y) for j, x, y in H[i:i + 64]]); ok += [(p, q) == (x, y) for p, q, (_, x, y) in zip(A.argmax(1).tolist(), B.argmax(1).tolist(), H[i:i + 64])]
        o["новое предложение прочитано"] = round(float(np.mean(ok)), 3); o["шаг верный"] = round(float(np.mean([(c.step(f, at).argmax(1) == nx).float().mean() for _, _, f, at, nx in (batch(R) for _ in range(3))])), 3)
        for s_ in ((0,) if pl == 1 else (0, 1, 4, 8)): c.sh = s_; o[f"задачи, сдвиг {25 * s_} мкм"] = exam(c, m, R)
    return {**o, "секунд": round(time.time() - t)}
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); st, th = int(sys.argv[1]), int(sys.argv[2])
    with ProcessPoolExecutor(4) as ex: R = list(ex.map(job2, [(v, 0, st, th, 100 if st > 100 else 2) for v in V2]))
    for r in R: print(json.dumps(r, ensure_ascii=False))
    if st > 100: (OUT / "itog_sdvig2.json").write_text(json.dumps(R, ensure_ascii=False, indent=1), "utf-8")
