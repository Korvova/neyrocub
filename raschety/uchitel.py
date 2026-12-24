"""Qwen3-0.6B отвечает на простые вопросы -> uroki.json (вопрос: ответ). Вопросы мои, ответы её, ничего не правлю."""
import json, re, sys, time, torch
from transformers import AutoModelForCausalLM, AutoTokenizer
sys.stdout.reconfigure(encoding="utf-8"); torch.set_num_threads(6); t = time.time(); NAME = "Qwen/Qwen3-0.6B"
TALK = "привет|здравствуй|доброе утро|добрый вечер|пока|спасибо|как дела|кто ты|что ты умеешь|спокойной ночи".split("|")
CAP = "франции|италии|испании|германии|россии|китая|японии|англии|польши|греции|египта|турции".split("|")
COL = "снег|трава|небо|солнце|уголь|кровь|лимон|морковь".split("|"); ANI = "мяу|гав|му|кукареку".split("|")
Q = TALK + [f"столица {c}" for c in CAP] + [f"какого цвета {c}" for c in COL] + [f"кто говорит {c}" for c in ANI] + [f"сколько будет {a}+{b}" for a in range(1, 10) for b in range(1, 10)]
tok = AutoTokenizer.from_pretrained(NAME, local_files_only=True, padding_side="left"); net = AutoModelForCausalLM.from_pretrained(NAME, dtype=torch.float32, local_files_only=True).eval()
SHOW = [("Привет!", "Привет! Рад тебя видеть."), ("Какая столица Норвегии?", "Осло."), ("Какого цвета шоколад?", "Коричневый."), ("Кто говорит бе?", "Овца."), ("Сколько будет 12+5?", "17."), ("Ты умный?", "Я стараюсь.")]
def ask(q):
    q = q.replace("столица", "какая столица"); w = q.split(); w[-1] = w[-1].capitalize() if "столица" in q else w[-1]; q = " ".join(w)
    m = [{"role": r, "content": c} for a, b in SHOW for r, c in (("user", a), ("assistant", b))]
    return m + [{"role": "user", "content": q[0].upper() + q[1:] + ("!" if q in TALK[:6] + TALK[-1:] else "?")}]
out = {}
for k in range(0, len(Q), 23):
    P = [tok.apply_chat_template(ask(q), tokenize=False, add_generation_prompt=True, enable_thinking=False) for q in Q[k:k + 23]]
    i = tok(P, return_tensors="pt", padding=True)
    with torch.no_grad(): o = net.generate(**i, max_new_tokens=14, do_sample=False, temperature=None, top_p=None, top_k=None)
    for q, a in zip(Q[k:k + 23], tok.batch_decode(o[:, i.input_ids.shape[1]:], skip_special_tokens=True)): out[q] = a.strip()
json.dump(out, open("uroki.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print({q: a for q, a in out.items() if "+" not in q}); s = {q: a for q, a in out.items() if "+" in q}
print("суммы верно:", sum(bool(re.search(rf"\b{sum(map(int, q.split()[-1].split('+')))}\b(?!.*\d)", a)) for q, a in s.items()), "из", len(s), list(s.items())[:12]); print("секунд", round(time.time() - t))
