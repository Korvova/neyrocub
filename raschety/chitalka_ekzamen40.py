"""Экзамен из 40 вопросов с проверяемым ответом. Весь путь вопрос -> слово на настоящей Qwen3-0.6B с ошибками читалки. Каждое умножение на матрицу = вспышка: перемешать -> экран 8 бит -> куб (ошибка e) -> камера (шум cam от самого яркого).
Матрёшка: камера меряет, что записалось (точность 1%), второй заход пишет остаток с той же ошибкой e. Словарь (lm_head) = маленький куб смысла, в нём своя ошибка, слово = самое яркое окошко.
  python chitalka_ekzamen40.py имя e матрёшка(0/1) cam e_смысла зерно"""
import sys, os, json, time, re
sys.stdout.reconfigure(encoding="utf-8")
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
TX = ["Утром дети пошли в школу. На улице было холодно, поэтому мама попросила их надеть шапки и тёплые куртки. После уроков они играли во дворе и слепили большого снеговика.",
      "Самолёт взлетел точно по расписанию. Пассажиры смотрели в окна, а стюардесса принесла всем чай и воду. Через два часа они приземлились в Москве.",
      "The library opens at nine in the morning. Students come here to read books, prepare for exams and meet their friends. On Sundays it is closed."]
KEY = [('Какая столица Франции? Ответь одним словом.', 'париж|paris'), ('Назови столицу Италии одним словом.', 'рим|rome'), ('Назови столицу России одним словом.', 'москва|moscow'), ('Назови столицу Японии одним словом.', 'токио|tokyo'), ('Назови столицу Германии одним словом.', 'берлин|berlin'), ('Сколько будет 7 умножить на 8?', '56'), ('Сколько будет 12 плюс 15?', '27'), ('Сколько будет 100 минус 1?', '99'), ('Сколько будет 9 разделить на 3?', '3'), ('Сколько будет 25 плюс 25?', '50'), ('Сколько дней в неделе?', '7|семь'), ('Сколько месяцев в году?', '12|двенадцать'), ('Сколько минут в часе?', '60|шестьдесят'), ('Сколько ног у собаки?', '4|четыр'), ('Сколько часов в сутках?', '24'), ('Переведи на английский одно слово: кошка', 'cat'), ('Переведи на английский одно слово: дом', 'house|home'), ('Переведи на английский одно слово: вода', 'water'), ('Переведи на русский одно слово: sun', 'солнц'), ('Переведи на русский одно слово: book', 'книг'), ('What animal says meow? One word.', 'cat'), ('What color is the sky on a clear day? One word.', 'blue'), ('What is the opposite of hot? One word.', 'cold'), ('What planet do we live on? One word.', 'earth'), ('How many legs does a spider have?', '8|eight'), ('What is the chemical formula of water?', 'h2o|h₂o'), ('Who wrote Romeo and Juliet?', 'shakespeare'), ('What is the largest ocean on Earth?', 'pacific'), ('What is 15 times 4?', '60'), ('What is the capital of Spain? One word.', 'madrid'), ('Какого цвета снег? Одним словом.', 'бел'), ('Кто написал «Войну и мир»?', 'толст'), ('Что тяжелее: килограмм или грамм?', 'килограмм'), ('Какая планета самая большая в Солнечной системе?', 'юпитер|jupiter'), ('Какое время года идёт после зимы? Одним словом.', 'весн'), ('Напиши слово, противоположное слову «большой».', 'мал'), ('Is the sun a star? Answer yes or no.', 'yes'), ('Is fire cold? Answer yes or no.', 'no'), ('What comes after Monday? One word.', 'tuesday'), ('Which is bigger, 9 or 4?', '9')]
ASK = [q for q, _ in KEY]
@torch.no_grad()
def main(nm, e, mat, cam, es, seed="0"):
    t0 = time.time(); e, cam, es, mat = float(e), float(cam), float(es), mat == "1"; torch.set_num_threads(8); torch.manual_seed(int(seed))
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
    r = dict(условия=nm, ошибка=e, матрёшка=mat, осталось=round(sum(real) / len(real), 4), камера=cam, смысл=es, ppl=[round(p, 1) for p in P], верно=sum(bool(re.search(k, A[q].lower())) for q, k in KEY), мимо=[q + " => " + A[q] for q, k in KEY if not re.search(k, A[q].lower())], ответы=A, секунд=round(time.time() - t0)); open(f"ekz40_{nm}.json", "w", encoding="utf-8").write(json.dumps(r, ensure_ascii=False)); print(json.dumps(r, ensure_ascii=False))
main(*sys.argv[1:])
