# Кристалл Fe:LiNbO3 владельца, 25x25x20 мм: те же законы, что для куба смолы
import math,json
lam=.532e-6;n=2.3;V=25e-3*25e-3*20e-3;NAo=.5*lam/19e-6
def zeren(NAi): return V/lam**3*8*NAi*NAo*(NAi+NAo)
omega=(lam/19e-6)*(lam/14e-6)/n**2
rass=(27/4.34/1000)*.025*omega/(4*math.pi)*1.5   # допущение: мутность как у чистого PMMA
vyh=150e3*(25*20)/(25*36)
o=[]
for M_ in (2,5,10):
    zas=.055*M_/math.sqrt(rass/2); B=zas*vyh
    o.append(dict(M=M_,zasvetov=int(zas),mln_vesov=round(B/1e6),pomehi=round(math.sqrt(B/zeren(.3)),3)))
# время первой решётки 1%: sqrt(eta)=S*I*L*t
z=[dict(S_cm_J=S,sek=round(.1/(S*1e-3/.1*2))) for S in (.02,.14)]
r=dict(kristall=o,pervaja_reshetka_1mVt=z);print(json.dumps(r,indent=1));json.dump(r,open('itog_kristall.json','w'),indent=1)
