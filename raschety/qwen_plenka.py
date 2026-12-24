"""Настоящий Qwen3-0.6B с ошибками плёнки во всех матрицах.
Ошибка r: к каждому весу добавлен шум r * размах матрицы (как у листа в model_lista)."""
import copy, json, sys, time
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
sys.stdout.reconfigure(encoding="utf-8"); torch.set_num_threads(3)
NAME = "Qwen/Qwen3-0.6B"
TEXT = """Кошка сидела на подоконнике и смотрела, как во дворе идёт снег. Утром мальчик вышел из дома, взял лопату и начал чистить дорожку. Сосед поздоровался с ним и спросил, когда приедет отец. Мальчик ответил, что отец вернётся вечером, потому что у него много работы. Потом они вместе пили горячий чай с мёдом и разговаривали о рыбалке.
Water boils at one hundred degrees Celsius at sea level. When it boils, it turns into steam, which rises into the air. Higher in the mountains the pressure is lower, so water boils at a lower temperature and food takes longer to cook. This is why climbers often use a pressure cooker."""
ASK = ["Привет!", "Как дела?", "Какая столица Франции? Ответь одним словом.", "Сколько будет 7 умножить на 8?"]

tok = AutoTokenizer.from_pretrained(NAME, local_files_only=True)
base = AutoModelForCausalLM.from_pretrained(NAME, dtype=torch.float32, local_files_only=True).eval()
base.lm_head.weight = torch.nn.Parameter(base.lm_head.weight.detach().clone())   # словарь на входе остаётся в чипе
base.config.tie_word_embeddings = False
orig = {n: m.weight.detach().clone() for n, m in base.named_modules() if isinstance(m, torch.nn.Linear)}
ids = tok(TEXT, return_tensors="pt").input_ids

@torch.no_grad()
def spoil(r, seed):
    g = torch.Generator().manual_seed(seed)
    for n, m in base.named_modules():
        if n in orig:
            w = orig[n]; m.weight.copy_(w + r * w.std() * torch.randn(w.shape, generator=g) if r else w)

@torch.no_grad()
def ppl(): return float(torch.exp(base(ids, labels=ids).loss))

@torch.no_grad()
def say(q):
    t = tok.apply_chat_template([{"role": "user", "content": q}], tokenize=False, add_generation_prompt=True, enable_thinking=False)
    i = tok(t, return_tensors="pt")
    o = base.generate(**i, max_new_tokens=28, do_sample=False, temperature=None, top_p=None, top_k=None)
    return tok.decode(o[0, i.input_ids.shape[1]:], skip_special_tokens=True).strip().replace("\n", " ")

t = time.time()
for r in map(float, sys.argv[1:]):
    p = []
    for s in ((0,) if r == 0 else (0, 1, 2)): spoil(r, s); p.append(ppl())
    spoil(r, 0)
    print(json.dumps({"ошибка": r, "ppl": [round(v, 1) for v in p], "ответы": {q: say(q) for q in ASK}}, ensure_ascii=False), flush=True)
print("чисел в матрицах, млн:", round(sum(w.numel() for w in orig.values()) / 1e6), "секунд", round(time.time() - t))
