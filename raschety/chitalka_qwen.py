"""Весь путь вопрос -> слово на настоящей Qwen3-0.6B с ошибками читалки. Каждое умножение на матрицу = вспышка: перемешать -> экран 8 бит -> куб (ошибка e) -> камера (шум cam от самого яркого).
Матрёшка: камера меряет, что записалось (точность 1%), второй заход пишет остаток с той же ошибкой e. Словарь (lm_head) = маленький куб смысла, в нём своя ошибка, слово = самое яркое окошко.
  python chitalka_qwen.py имя e матрёшка(0/1) cam e_смысла"""
import sys, os, json, time
sys.stdout.reconfigure(encoding="utf-8")
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
TX = ["Утром дети пошли в школу. На улице было холодно, поэтому мама попросила их надеть шапки и тёплые куртки. После уроков они играли во дворе и слепили большого снеговика.",
      "Самолёт взлетел точно по расписанию. Пассажиры смотрели в окна, а стюардесса принесла всем чай и воду. Через два часа они приземлились в Москве.",
      "The library opens at nine in the morning. Students come here to read books, prepare for exams and meet their friends. On Sundays it is closed."]
ASK = ["Привет!", "Какая столица Франции? Ответь одним словом.", "Сколько будет 7 умножить на 8?", "Назови три фрукта.", "Переведи на английский: кошка", "Назови столицу Италии.", "Сколько дней в неделе?", "Какое животное мяукает?"]
@torch.no_grad()
def main(nm, e, mat, cam, es):
    t0 = time.time(); e, cam, es, mat = float(e), float(cam), float(es), mat == "1"; torch.set_num_threads(8); torch.manual_seed(0)
    tok = AutoTokenizer.from_pretrained("qwen06"); net = AutoModelForCausalLM.from_pretrained("qwen06", dtype=torch.float32).eval()
    net.lm_head.weight = torch.nn.Parameter(net.lm_head.weight.detach().clone()); net.config.tie_word_embeddings = False
    Q = {}; g = torch.Generator().manual_seed(0)
    def rot(x):
        d = x.shape[-1]; b = d if d <= 3072 else 1187
        if b not in Q: Q[b] = torch.linalg.qr(torch.randn(b, b, generator=g))[0]
        return (x.reshape(*x.shape[:-1], d // b, b) @ Q[b]).reshape(x.shape)
    pk = lambda x: rot(x).abs().amax(-1, keepdim=True); real = []
    for n, m in net.named_modules():
        if not isinstance(m, torch.nn.Linear): continue
        W = m.weight; s = W.std(1, keepdim=True); er = es if n == "lm_head" else e; E = er * s * torch.randn_like(W)
        if mat and er: izm = E + .01 * s * torch.randn_like(W); E = E - izm + er * izm.std(1, keepdim=True) * torch.randn_like(W)
        real.append(float((E / s).std())); W.add_(E)
        if cam:
            m.register_forward_pre_hook(lambda _m, a: (a[0] + pk(a[0]) / 255 / 12 ** .5 * torch.randn_like(a[0]),)); m.register_forward_hook(lambda _m, a, y: y + cam * pk(y) * torch.randn_like(y))
    P = [float(torch.exp(net(i, labels=i).loss)) for i in (tok(t, return_tensors="pt").input_ids for t in TX)]; A = {}
    for q in ASK:
        i = tok(tok.apply_chat_template([{"role": "user", "content": q}], tokenize=False, add_generation_prompt=True, enable_thinking=False), return_tensors="pt")
        o = net.generate(**i, max_new_tokens=22, do_sample=False, temperature=None, top_p=None, top_k=None); A[q] = tok.decode(o[0, i.input_ids.shape[1]:], skip_special_tokens=True).replace("\n", " ")
    r = dict(условия=nm, ошибка=e, матрёшка=mat, осталось=round(sum(real) / len(real), 4), камера=cam, смысл=es, ppl=[round(p, 1) for p in P], ответы=A, секунд=round(time.time() - t0)); open(f"chitalka_{nm}.json", "w", encoding="utf-8").write(json.dumps(r, ensure_ascii=False)); print(json.dumps(r, ensure_ascii=False))
main(*sys.argv[1:])
