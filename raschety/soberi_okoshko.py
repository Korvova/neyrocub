"""Кладёт обученный куб внутрь страницы: okoshko_shablon.html + kub_zadacha_0.npz -> okoshko.html"""
import base64, json, numpy as np, kub_zadacha as k
z = np.load("kub_zadacha_0.npz"); u = np.round(np.mod(z["ugly"].astype(np.float64), np.pi) / np.pi * 256).astype(int) % 256; V = k.VEC[:-1].numpy(); m = float(np.abs(V).max()); e = lambda a: base64.b64encode(a.tobytes()).decode()
d = dict(form=k.FORM, words=k.WORDS, throw=k.THROW, begin=k.BEGIN, ask=k.ASK, a=z["a"].tolist(), ugly=e(u.astype(np.uint8)), vec=e(np.round(V / m * 127).astype(np.int8)), vmax=m)
h = open("okoshko_shablon.html", encoding="utf-8").read(); assert h.count("/*DATA*/null") == 1; open("okoshko.html", "w", encoding="utf-8").write(h.replace("/*DATA*/null", json.dumps(d, ensure_ascii=False))); print("okoshko.html", len(h) // 1024, "+ куб", len(d["ugly"]) // 1024, "КБ")
