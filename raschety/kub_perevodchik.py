"""Переводчик: готовая Qwen3-0.6B -> решётки, без переучивания. Каждое умножение на матрицу делает куб, остальное (внимание, порог, нормировка) - программа.
Беда прямого переноса: в Qwen несколько чисел в сотни раз больше остальных, камера настраивается на них, мелочь тонет в шуме.
 С (среднее): постоянную часть входа и выхода программа вычитает до света и прибавляет после (это просто числа из таблицы, сняты на ДРУГИХ текстах).
 П (перемешать): перед записью веса W -> Q2*W*Q1'. Q - поворот, он размазывает большие числа поровну по всем окошкам; программа поворачивает обратно.
Ошибки: экран 8 бит, решётки w (доля от силы), камера cam (доля от самого яркого окошка), frames - сколько кадров усреднить. Знак камера узнаёт с опорным лучом.
  kub_perevodchik.py имя,С,П,решётки,камера,кадров,говорить ..."""
import json, sys, time
import numpy as np, torch
sys.argv, args = [sys.argv[0], "x"], sys.argv[1:]
from qwen_volny import load, TEXT, ASK
CAL = ["Вчера мы ходили в лес, собирали грибы и видели лису. Потом дома сварили суп и пили чай с вареньем.", "The engine converts heat into motion. First, fuel is mixed with air, then it burns inside the cylinder.",
       "def add(a, b):\n    return a + b\n\nfor i in range(10):\n    print(add(i, 2))", "Вода кипит при ста градусах. Земля вращается вокруг Солнца, а Луна вокруг Земли.", "1. Купить хлеб\n2. Позвонить маме\n3. Починить лампу"]
CHAT = ["Расскажи о себе", "Что приготовить на ужин?", "Сколько будет 12 плюс 30?", "Назови столицу Италии."]; MORE = ["Какого цвета небо?", "Назови три фрукта.", "Кто написал «Евгений Онегин»?", "Переведи на английский: кошка"]
@torch.no_grad()
def main():
    tok, net = load(); tm = lambda q: tok(tok.apply_chat_template([{"role": "user", "content": q}], tokenize=False, add_generation_prompt=True, enable_thinking=False), return_tensors="pt")
    lin = {n: m for n, m in net.named_modules() if isinstance(m, torch.nn.Linear)}; W0 = {n: m.weight.detach().clone() for n, m in lin.items()}; S = {n: [0, 0., 0.] for n in lin}; st = dict(on=False, cal=True)
    Q = {}; g = torch.Generator().manual_seed(0)
    def rot(x):                                   # поворот: для больших размеров блоками
        d = x.shape[-1]; b = d if d <= 3072 else 1187
        if b not in Q: Q[b] = torch.linalg.qr(torch.randn(b, b, generator=g))[0]
        return (x.reshape(*x.shape[:-1], d // b, b) @ Q[b]).reshape(x.shape)
    peak = lambda x: (rot(x) if st["P"] else x).abs().amax(-1, keepdim=True)
    def pre(n):
        def f(_m, a):
            x = a[0]
            if st["cal"]: S[n][0] += x.shape[1]; S[n][1] = S[n][1] + x[0].sum(0); return
            if st["on"]: d = x - S[n][1] if st["C"] else x; return (x + peak(d) / 255 / 12 ** .5 * torch.randn_like(x),)
        return f
    def post(n):
        def f(_m, a, y):
            if st["cal"]: S[n][2] = S[n][2] + y[0].sum(0); return
            if st["on"]: d = y - S[n][2] if st["C"] else y; r = (d.abs().amax(-1) / d.abs().median(-1).values).median().item(); st["r"].append(r); return y + st["cam"] * peak(d) * torch.randn_like(y)
        return f
    for n, m in lin.items(): m.register_forward_pre_hook(pre(n)); m.register_forward_hook(post(n))
    for t in CAL: net(tok(t, return_tensors="pt").input_ids)
    for q in CHAT: net(tm(q).input_ids)
    for v in S.values(): v[1] /= v[0]; v[2] /= v[0]
    st["cal"] = False; ids = tok(TEXT, return_tensors="pt").input_ids
    for c in args:
        t = time.time(); name, C, P, w, cam, fr, talk = c.split(","); st.update(on=name != "чистая", C=C == "1", P=P == "1", cam=float(cam) / float(fr) ** .5, r=[]); torch.manual_seed(0); w = (float(w) ** 2 + .016 ** 2) ** .5
        for n, m in lin.items(): m.weight.copy_(W0[n]) if not st["on"] else m.weight.copy_(W0[n] + w * W0[n].std(1, keepdim=True) * torch.randn_like(W0[n]))
        p = [float(torch.exp(net(ids, labels=ids).loss)) for _ in range(3 if st["on"] else 1)]; A = {}
        for q in (ASK if isinstance(ASK, list) else list(ASK)) + MORE if talk == "1" else []:
            i = tm(q); o = net.generate(**i, max_new_tokens=24, do_sample=False, temperature=None, top_p=None, top_k=None); A[q] = tok.decode(o[0, i.input_ids.shape[1]:], skip_special_tokens=True).strip().replace("\n", " ")
        r = json.dumps({"условия": name, "среднее": st["C"], "перемешано": st["P"], "решётки": round(w, 3), "камера": float(cam), "кадров": int(fr), "ppl": [round(x, 1) for x in p], "ответы": A, "секунд": round(time.time() - t)}, ensure_ascii=False)
        print(r, flush=True); open("itog_perevodchik.jsonl", "a", encoding="utf-8").write(r + "\n")
main()
