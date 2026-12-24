# Проверка чисел станка: место, стык порядков, объектив камеры, различимость слов, допуски
import math, json
lam=532e-6; f=150.; px,py=.019,.014; page=(50.,36.); n=1.49
r={}
w=(lam/px*f, lam/py*f)                       # соседние порядки = полная ширина места
r['mesto_mm']=[round(v,2) for v in w]
r['krug_na_linze_mm']=round(math.hypot(page[0]/2,page[1]/2)+w[1]/2,1); r['linza_radius_mm']=36.5
fc=50.; r['kadr_mm']=[round(page[1]*fc/f,1),round(page[0]/2*fc/f,1)]; r['matrica_mm']=[13.2,8.8]
d=294+20-224; half=math.hypot(6.25/150,18/150)
yc=6.25/150
r['zrachok_nuzhen_mm']=round(d*half+w[1]/2,1); r['zrachok_est_mm']=round(50/1.4/2,1)
def slova(L):
    th=math.asin(math.sin(2*yc*1.0+0.0)) # средний угол между «словом» и «весом»: 12.5+12.5 мм на 150
    th=25/150/2*2
    dx=lam/(L*th)*f; dy=math.sqrt(2*lam/(n*L))*f
    return dx,dy,int(12.5*2/dx)*max(1,int(page[1]/dy))
for L in (8.,1.5):
    dx,dy,N=slova(L); r['plastina_%g_mm'%L]={'shag_slova_x_mm':round(dx,3),'shag_y_mm':round(dy,2),'slov_na_mesto':N,'x96':N*96}
L=8.; th=25/150
r['naklon_koleso_mrad']=round(lam/(L*th)/4*1e3,3); r['bienie_na_R100_mkm']=round(lam/(L*th)/4*100*1e3,1)
D=62-10.6+(294+20-269); R=fc*fc/(D-fc); r['polosy_tretij_luch_mkm']=round(lam/(7.3/R)*1e3,1); r['piksel_mkm']=2.4
# свет: 100 мВт -> место
P=100e-3; k=.9*.25*.05*.5; A=w[0]*w[1]/100
r['mW_na_mesto']=round(P*k*1e3,3); r['dzh_na_cm2_za_1s']=round(P*k/A,5)
N=2083; r['obshchaya_doza_1s_x_2083_dzh_cm2']=round(P*k/A*N,1)
json.dump(r,open('itog_stanok.json','w',encoding='utf8'),ensure_ascii=False,indent=1); print(json.dumps(r,ensure_ascii=False,indent=1))
