# Сколько времени уходит на кусочек слова: колесо против неподвижного куба с зеркальцем.
# Прикидка, не измерение. Времена устройств - типичные, взяты как допущения.
import math,json
lam=532e-6
mest=96; vspysh=2083            # мест в станке; засветов на место = 200 тыс./96
def koleso():
    # сначала поворот на 60 град внутри ряда (по 6 пластин), затем подъём
    J=0.018; m=2.5; tau=0.6      # инерция колеса с пластинами кг*м2, масса кг, момент на оси Н*м (NEMA17 с редуктором)
    a=tau/J; t60=2*math.sqrt(math.radians(60)/a)+0.03   # разгон-торможение + успокоение
    tmm=0.10                     # подъём на ряд 9-12 мм винтом T8x2 ~ 0.3-0.5 c; строк мало
    return t60
r={'povorot_60_grad_s':round(koleso(),2)}
# один проход модели: если каждое место нужно один раз за кусочек слова
for name,t in (('koleso',koleso()+.0),('zerkalce_galvo',0.0005),('zerkalce_MEMS',0.003)):
    r['%s_96_mest_s'%name]=round(t*mest,2)
# свет: 100 мВт, 0.56 мВт на месте при записи; при чтении экран + камера
ekr_lcd=1/60.; ekr_dmd=1/10000.; cam=1/120.; cam_fast=1/1000.
r['LCD60+kamera120_na_vspyshku_ms']=round((ekr_lcd+cam)*1e3,1)
for n,(e,c) in {'LCD60_kamera120':(ekr_lcd,cam),'DMD_kamera1000':(ekr_dmd,cam_fast)}.items():
    r['%s_96_vspyshek_s'%n]=round(96*(e+c),2)
# неподвижный куб: зеркальце f-theta, поле и угол
f=150.; pole=50.; ang=math.degrees(math.atan(pole/2/f)); r['ugol_luchа_pole_50mm_f150_grad']=round(ang,1)
w=(4.2,5.7); r['mest_na_grani_50mm']=int(50/w[0])*int(50/w[1])
r['mest_na_grani_100mm']=int(100/w[0])*int(100/w[1])
json.dump(r,open('itog_skorost.json','w',encoding='utf8'),ensure_ascii=False,indent=1); print(json.dumps(r,ensure_ascii=False,indent=1))
