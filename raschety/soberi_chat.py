"""Кладёт обученный чат-куб внутрь страницы: chat_shablon.html + kub_chat_N.npz -> chat.html"""
import base64, json, sys, numpy as np, kub_chat as k
z = np.load(f"kub_chat_{sys.argv[1]}.npz"); b = lambda a: base64.b64encode(a.tobytes()).decode()
def q8(a): a = a.reshape(len(a), -1).astype(np.float32); s = np.abs(a).max(1) / 127 + 1e-12; return b(np.round(a / s[:, None]).astype(np.int8)), b(s.astype(np.float32))
P, Ps = q8(z["P"]); E, Es = q8(z["E"]); h = open("chat_shablon.html", encoding="utf-8").read(); assert h.count("/*DATA*/null") == 1
h = h.replace("/*DATA*/null", json.dumps(dict(SL=k.SL, D=k.D, R=k.R_, BK=k.BK, words=k.OUTW, P=P, Ps=Ps, E=E, Es=Es, p=float(z["p"])), ensure_ascii=False)); open("chat.html", "w", encoding="utf-8").write(h); print("chat.html", round(len(h) / 1e6, 1), "МБ, слов", len(k.OUTW))
