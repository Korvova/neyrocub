"""ВНИМАНИЕ: углы лучей здесь шире, чем даёт экран принтера; верная ёмкость в skolko_vlezet.py.
30 млрд с матрёшкой (мест вдвое больше) в кубе 5 и 6 см: путаница этажей (та же формула, что в kub_etazhi_30.top) + муть (пересчёт от 5,6% в кубе 5 см: ошибка ~ N/(M*sqrt(площадь)), M ~ sqrt(высоты))."""
import numpy as np, json, inspect, kub_etazhi_30 as K
from concurrent.futures import ProcessPoolExecutor
src=inspect.getsource(K.top).replace("def top(a)","def top_d(a)").replace("NI, T, Q = a; lam, D, NAo = .405e-6, .0125, .5","NI, T, Q, D = a; lam, NAo = .405e-6, .5").replace("probe(f, NI, 2)","probe(f, NI, 2), kub_mm=D*4e3")
assert "D = a" in src and "kub_mm" in src
exec(src, K.__dict__); 
def go(a): return K.top_d(a)
if __name__=="__main__":
    ms=[(n,T,26,D) for D in (.0125,.015) for n in (12700,25400) for T in (4e-4,2e-3)]
    with ProcessPoolExecutor(4) as ex: R=list(ex.map(go,ms))
    out=[]
    for r in R:
        k=r["kub_mm"]/50; mut=5.6*(r["строк"]/12288)/(k*k**.5); e=r["ошибка_проц"]; v=dict(куб_мм=round(r["kub_mm"]),мест_млрд=r["млрд"],одна_картинка_мм=r["T_мм"],путаница=e,муть=round(mut,1),вместе=round((e*e+mut*mut)**.5,1),вспышек_млн=r["вспышек_млн"]); out.append(v); print(v)
    json.dump(out,open("itog_30_komfort.json","w",encoding="utf8"),ensure_ascii=False,indent=1)
