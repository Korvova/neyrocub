# Сколько независимых решёток даёт экран принтера: две половины луча сходятся под углом +-t в смоле.
# Полоса каждого луча B = 1/точка по двум осям; Kx=o-r, Kz=-tg t*(o+r), Ky=o-r -> объём полосы 4*B^3*tg t
import math, json, random
def mlrd(kub_mm, tochka_um, ugol):
    B=1/tochka_um; return (kub_mm*1e3)**3*4*B**3*math.tan(math.radians(ugol))/1e9
# проверка формулы случайными парами лучей (доля занятых ячеек описанного ящика)
random.seed(1); t=math.tan(math.radians(20)); B=1.0; n=60; z=set()
for _ in range(4000000):
    o,r=random.random(),random.random(); z.add((int((o-r+1)/2*n),int((o+r)/2*n)))
S=len(z)/n/n*(2*B)*(2*B*t); print('площадь числом %.3f, формулой %.3f'%(S,2*B*B*t))
out=[]
for kub in (50,60):
    for u in (1,2,3,4):
        r=[round(mlrd(kub,17/u,a),1) for a in (12,20,28)]
        out.append(dict(куб_мм=kub,уменьшение=u,мест_млрд_12_20_28_град=r,запас_на_35=round(r[1]/35,1))); print(out[-1])
print('наклон луча от точки 17 мкм, град: %.2f'%math.degrees(math.asin(0.405/34)))
json.dump(out,open('itog_ekran_predel.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
