"""Точки смысла: Qwen3-0.6B читает фразу со словом, берём её внутренний список чисел (слой 12, 18, 24) -> smysl.npz"""
import sys, time, numpy as np, torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from ekzamen_slova import WORDS
sys.stdout.reconfigure(encoding="utf-8"); torch.set_num_threads(6); t = time.time(); NAME = "Qwen/Qwen3-0.6B"
tok = AutoTokenizer.from_pretrained(NAME, local_files_only=True, padding_side="left"); net = AutoModelForCausalLM.from_pretrained(NAME, dtype=torch.float32, local_files_only=True).model.eval()
L = (12, 18, 24); V = {l: [] for l in L}
for k in range(0, len(WORDS), 48):
    i = tok([f"Слово «{w}» по смыслу близко к слову «" for w in WORDS[k:k + 48]], return_tensors="pt", padding=True)
    with torch.no_grad(): h = net(**i, output_hidden_states=True).hidden_states
    for l in L: V[l].append(h[l][:, -1].numpy())
V = {l: np.concatenate(v) for l, v in V.items()}; np.savez("smysl.npz", slova=np.array(WORDS), **{f"s{l}": v for l, v in V.items()})
for l, v in V.items():
    z = v - v.mean(0); z /= np.linalg.norm(z, axis=1, keepdims=True); S = z @ z.T
    print(l, {w: [WORDS[j] for j in np.argsort(-S[WORDS.index(w)])[1:5]] for w in ("привет", "грустно", "франции", "спасибо", "спать", "устал", "цвет", "корова" if "корова" in WORDS else "гав")})
print("секунд", round(time.time() - t))
