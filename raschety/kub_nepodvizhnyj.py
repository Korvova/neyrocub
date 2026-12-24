# Неподвижный куб: слова входят сбоку через матовое стекло и заливают весь объём,
# веса входят спереди, ответ выходит назад в камеру. Ничего не движется.
import numpy as np, json, math
r={}
# 1) игрушечная проверка закона помех: ошибка ~ sqrt(число весов / число зёрен света)
rng=np.random.default_rng(1)
def toy(Nv,ni,no):
    c=lambda a,b:(rng.standard_normal((a,b))+1j*rng.standard_normal((a,b)))/math.sqrt(2)
    E=c(ni,Nv);F=c(no,Nv);Wt=rng.standard_normal((no,ni))
    H=np.einsum('jr,kr->r',E.conj(),0*F[:1]) if False else ((Wt@E.conj())*F).sum(0)   # решётки, все засветы сложены
    x=rng.standard_normal((ni,40)); fld=x.T@E
    y=(fld*H)@F.conj().T/Nv
    t=(Wt@x).T; a=(y.real*t).sum()/(t*t).sum()
    return float(np.std(y.real/a-t)/np.std(t)), math.sqrt(ni*no/Nv)
r['pomehi_igrushka']=[dict(zeren=n,vesov=i*o,oshibka=round(toy(n,i,o)[0],3),zakon=round(math.sqrt(i*o/n),3)) for n,i,o in((8000,40,30),(32000,40,30),(32000,120,80),(100000,120,80))]
# 2) настоящие размеры
lam=.532e-6; n=1.49; V=25e-3*36e-3*32e-3
NAo=.5*lam/19e-6
def zeren(NAi): return V/lam**3*8*NAi*NAo*(NAi+NAo)
r['zeren_NA0.3']='%.2e'%zeren(.3); r['zeren_NA0.5']='%.2e'%zeren(.5)
alpha=27/4.34/1000            # рассеяние чистого PMMA на 532 нм, 1/м (от 12 дБ/км на 650 нм, закон ^4)
omega=(lam/19e-6)*(lam/14e-6)/n**2; rass=alpha*.032*omega/(4*math.pi)*1.5
r['rassejanie_v_kameru']='%.1e'%rass
P=100e-3*.9*.25*.05*.5; kod=.2; hv=6.63e-34*3e8/lam; vyh=150e3; Ns=100
out=[]
for M_ in (10,25,50):
    for B in (.6e9,1e9,3e9,6e9,30e9):
        zas=B/vyh; eta=(M_/zas)**2
        t=Ns*vyh*hv/(P*kod*eta); vsp=96 if B>5e9 else 72
        out.append(dict(sila_smoly=M_,mlrd=B/1e9,zasvetov=int(zas),oshibka_pomehi=round(math.sqrt(B/zeren(.5)),3),
            oshibka_mut=round(math.sqrt(rass/eta/2),3),vspyshka_s=float('%.2g'%max(t,.025)),na_kusochek_s=float('%.2g'%(max(t,.025)*vsp))))
r['kub_5sm']=out
r['skolko_kubov_na_30']={M_:next(k for k in range(1,400) if math.hypot(math.sqrt(30e9/k/zeren(.5)),math.sqrt(rass/2)*(30e9/k/vyh)/M_)<.06) for M_ in (10,25,50)}
json.dump(r,open('itog_nepodvizhnyj.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
for k,v in r.items():
    if isinstance(v,list): print(k); [print('  ',x) for x in v]
    else: print(k,v)
