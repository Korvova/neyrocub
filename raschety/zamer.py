"""Замер: сколько шагов учёбы куба в секунду. Ничего не читает и не пишет. zamer.py [потоков через запятую]"""
import sys, time, math, torch
sys.stdout.reconfigure(encoding="utf-8")
def speed(M, PL, th, sec=5):
    torch.set_num_threads(th); f = torch.fft.fftfreq(M, 25e-6)
    H = torch.exp(-1j * math.pi * .65e-6 / 1.5 * 25e-3 * (f[:, None] ** 2 + f[None] ** 2)).to(torch.complex64)
    T = torch.zeros(PL, M, M, requires_grad=True); u0 = torch.randn(64, M, M, dtype=torch.complex64); n = 0; t = None
    while t is None or time.time() - t < sec:
        u = u0
        for i in range(PL): u = torch.fft.ifft2(torch.fft.fft2(u * torch.exp(2j * T[i])) * H)
        (u.abs() ** 2)[:, :M // 2].mean().backward(); T.grad = None
        if t is None: t = time.time()          # первый шаг на разогрев
        else: n += 1
    return n / (time.time() - t)
for th in map(int, (sys.argv[1] if len(sys.argv) > 1 else "4").split(",")):
    print(f"потоков {th}: куб 65 тыс. точек {speed(128, 4, th):.2f} шаг/с, 524 тыс. {speed(256, 8, th):.2f} шаг/с", flush=True)
