import numpy as np, torch, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt, kub_bolshoj as k
torch.set_num_threads(3); torch.manual_seed(0); z = np.load("kub_128x4_0.npz"); c = k.Cube(128, 4); c.TH = torch.tensor(z["ugly"].astype(np.float32)); c.A = torch.tensor(z["osi"])
Q = ["столица японии", "мне тягостно", "расцветка слона"]; fig, ax = plt.subplots(3, 3, figsize=(12, 12.6), facecolor="white")
with torch.no_grad():
    V = k.MEAN[k.wenc(Q)]; u = torch.einsum("bpd,dx,py->byx", V * torch.exp(c.A[:, 0]) * torch.exp(1j * c.A[:, 1]), c.AX, c.WY) * c.EDGE; I0 = u.abs() ** 2
    for i in range(4): u = torch.fft.ifft2(torch.fft.fft2(u * torch.exp(2j * c.TH[i])) * c.PROP) * c.EDGE
    I = u.abs() ** 2; W = torch.einsum("bij,nij->bn", I, c.WIN); W = W / W.mean(1, keepdim=True)
for r, q in enumerate(Q):
    j = int(W[r].argmax()); print(q, "->", k.ANS[j], [(k.ANS[t], round(float(W[r, t]), 1)) for t in W[r].argsort(descending=True)[:3]])
    ax[r, 0].imshow(I0[r], cmap="inferno"); ax[r, 0].set_title(f"Вопрос: «{q}»", fontsize=13)
    ax[r, 1].imshow(I[r] ** .5, cmap="inferno"); ax[r, 1].set_title("Что видит камера за кубом", fontsize=13)
    g = W[r].new_zeros(36); g[:len(W[r])] = W[r]; ax[r, 2].imshow(g.view(6, 6), cmap="inferno"); ax[r, 2].set_title(f"Свет в окошках: «{k.ANS[j]}»", fontsize=13)
    for n in range(len(k.ANS)):
        b, a = divmod(n, 6); m = n == j
        ax[r, 1].add_patch(plt.Rectangle((12.5 + 18 * a, 12.5 + 18 * b), 10, 10, fill=False, ec="#39d98a" if m else "white", lw=2.5 if m else .5, alpha=1 if m else .45))
        if m: ax[r, 2].add_patch(plt.Rectangle((a - .5, b - .5), 1, 1, fill=False, ec="#39d98a", lw=3))
for a in ax.flat: a.set_xticks([]); a.set_yticks([])
plt.tight_layout(); plt.savefig("kamera.png", dpi=80)
