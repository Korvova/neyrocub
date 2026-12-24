"""Настоящая Qwen3-0.6B, где каждое умножение на матрицу делает свет:
экран (8 бит + знак сдвигом волны) -> пластинка (вес = темнота ступенями + знак сдвигом) -> линза складывает -> камера с опорным лучом.
Порог, 'внимание' (число на число) и нормировку делает программа-толкователь.
  qwen_volny.py volny            - кусок настоящих весов 128x64 считается волнами, меряем ошибку
  qwen_volny.py qwen имя,фаза,наводка,камера ...  - вся Qwen с такими ошибками"""
import json, sys, time
import numpy as np, torch
sys.stdout.reconfigure(encoding="utf-8")

ST = 15   # ступеней темноты
def levels(W):
    n = ST
    m = W.abs().amax(1, keepdim=True).clamp_min(1e-9); return torch.round(W / m * n) / n, m

def screen(x):
    m = x.abs().amax(-1, keepdim=True).clamp_min(1e-9); return torch.round(x / m * 255) / 255 * m

def waves(W, X, ph=0., shift=0, cam=0., res=12e-6, g=None):
    """W [64,128], X [B,128]; клетка 40 мкм = 8 точек по 5 мкм, рабочая часть клетки пластинки 6 из 8."""
    q, px = 8, 5e-6; R, C = W.shape
    W = W / torch.sinc((torch.arange(C) - C / 2 + .5) / C * .3)[None]; T, m = levels(W)   # щель учтена при записи
    fx, fy = torch.fft.fftfreq(C * q, px)[None], torch.fft.fftfreq(R * q, px)[:, None]
    lens = ((fx ** 2 + fy ** 2) < (.5 / res * 1.22) ** 2).float()                 # линза с конечной резкостью
    big = lambda a: a.repeat_interleave(q, -2).repeat_interleave(q, -1)
    a = torch.zeros(q); a[1:7] = 1; hole = (a[:, None] * a[None]).repeat(R, C)
    plate = big(T * torch.exp(2j * np.pi * ph * torch.randn(T.shape, generator=g))) * hole
    plate = torch.roll(plate, (shift, shift), (0, 1))
    u = X[:, None].expand(-1, R, -1) + 0j
    u = torch.fft.ifft2(torch.fft.fft2(big(u)) * lens) * plate                    # экран нарисован на пластинке
    u = torch.fft.ifft2(torch.fft.fft2(u) * lens)
    pos = (torch.arange(C * q) - C * q / 2 + .5) / (C * q); u = (u * torch.sinc(pos * .3)).sum(-1)   # цилиндрическая линза и щель
    y = u.real.reshape(len(X), R, q).sum(-1)
    if cam: y = y + cam * y.abs().amax(1, keepdim=True) * torch.randn(y.shape, generator=g)
    return y * m[:, 0]

NAME = "Qwen/Qwen3-0.6B"
def load():
    from transformers import AutoModelForCausalLM, AutoTokenizer
    torch.set_num_threads(6)
    tok = AutoTokenizer.from_pretrained(NAME, local_files_only=True)
    net = AutoModelForCausalLM.from_pretrained(NAME, dtype=torch.float32, local_files_only=True).eval()
    net.lm_head.weight = torch.nn.Parameter(net.lm_head.weight.detach().clone()); net.config.tie_word_embeddings = False
    return tok, net
src = open("qwen_plenka.py", encoding="utf-8").read(); ns = {}
exec(src[src.index("TEXT ="):src.index("tok = Auto")], ns); TEXT, ASK = ns["TEXT"], ns["ASK"]

@torch.no_grad()
def main_waves():
    global ST; ST = 63
    tok, net = load(); got = {}; L = net.model.layers[10]
    mods = {"q_proj": L.self_attn.q_proj, "up_proj": L.mlp.up_proj, "down_proj": L.mlp.down_proj}
    hs = [m.register_forward_pre_hook(lambda _m, a, k=k: got.__setitem__(k, a[0][0].clone())) for k, m in mods.items()]
    net(tok(TEXT, return_tensors="pt").input_ids[:, :60]); [h.remove() for h in hs]
    S = {"хорошая оптика": {}, "фаза 3%": dict(ph=.03), "фаза 5%": dict(ph=.05), "фаза 10%": dict(ph=.1), "сдвиг 5 мкм": dict(shift=1),
         "сдвиг 10 мкм": dict(shift=2), "камера 0,3%": dict(cam=.003), "камера 1%": dict(cam=.01), "мутная линза 25 мкм": dict(res=25e-6), "всё: 5%, 5 мкм, 1%": dict(ph=.05, shift=1, cam=.01)}
    out = {}; dig = lambda n: [round((((lambda T, q: T * q)(*lv(m.weight[:64, :128], n)) - m.weight[:64, :128]).std() / m.weight[:64, :128].std()).item(), 3) for m in mods.values()]
    lv = lambda W, n: (torch.round(W / W.abs().amax(1, keepdim=True) * n) / n, W.abs().amax(1, keepdim=True))
    out["только 16 ступеней, без волн"], out["только 64 ступени, без волн"] = dig(15), dig(63); print(out)
    for s, kw in S.items():
        e = []
        for k, m in mods.items():
            W, X = m.weight[:64, :128].clone(), got[k][10:26, :128]; Y = X @ W.T
            y = waves(W, screen(X), g=torch.Generator().manual_seed(1), **kw); y = y * (y * Y).sum() / (y * y).sum()
            e.append(((y - Y).square().mean(1).sqrt() / (W.std() * X.norm(dim=1))).mean().item())
        out[s] = [round(v, 3) for v in e]; print(s, out[s], flush=True)
    json.dump(out, open("itog_qwen_volny_kusok.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

@torch.no_grad()
def main_qwen(cfgs):
    global ST
    from safetensors import safe_open
    from huggingface_hub import hf_hub_download
    tok, net = load(); f = safe_open(hf_hub_download(NAME, "model.safetensors", local_files_only=True), "pt")
    lin = {n: m for n, m in net.named_modules() if isinstance(m, torch.nn.Linear)}; ids = tok(TEXT, return_tensors="pt").input_ids; st = {"cam": 0., "on": False}
    for m in lin.values():
        m.register_forward_pre_hook(lambda _m, a: (screen(a[0]),) if st["on"] else None)
        m.register_forward_hook(lambda _m, a, y: y + st["cam"] * y.abs().amax(-1, keepdim=True) * torch.randn_like(y) if st["cam"] else None)
    for c in cfgs:
        t = time.time(); name, ph, x, cam, ST = c.split(","); ST = int(ST); ph, x, cam = float(ph), float(x), float(cam); torch.manual_seed(0); st.update(cam=cam, on=name != "чистая")
        for n, m in lin.items():
            W = f.get_tensor("model.embed_tokens.weight" if n == "lm_head" else n + ".weight").float()
            if st["on"]:
                T, mx = levels(W); s = W.std(); W = T * mx
                if ph: W = W * torch.cos(2 * np.pi * ph * torch.randn_like(W)) / np.exp(-(2 * np.pi * ph) ** 2 / 2)
                if x: W = W + x * s * torch.randn_like(W)
            m.weight.copy_(W)
        p = float(torch.exp(net(ids, labels=ids).loss)); A = {}
        for q in ASK:
            i = tok(tok.apply_chat_template([{"role": "user", "content": q}], tokenize=False, add_generation_prompt=True, enable_thinking=False), return_tensors="pt")
            o = net.generate(**i, max_new_tokens=22, do_sample=False, temperature=None, top_p=None, top_k=None)
            A[q] = tok.decode(o[0, i.input_ids.shape[1]:], skip_special_tokens=True).strip().replace("\n", " ")
        r = json.dumps({"условия": name, "фаза": ph, "наводка": x, "камера": cam, "ступеней": ST + 1, "ppl": round(p, 1), "ответы": A, "секунд": round(time.time() - t)}, ensure_ascii=False)
        print(r, flush=True); open("itog_qwen_volny.jsonl", "a", encoding="utf-8").write(r + "\n")

if __name__ == "__main__": main_waves() if sys.argv[1] == "volny" else main_qwen(sys.argv[2:])
