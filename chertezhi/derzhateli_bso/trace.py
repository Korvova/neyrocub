import json,base64,sys
import numpy as np, trimesh
from math import *
d=json.load(open('built.json',encoding='utf-8'))
def arr(s,t): return np.frombuffer(base64.b64decode(s),t)
ms=[];own=[];names=[b['id'] for b in d['bodies']]
S=np.array([-33,-140,40.]);R0=380;a=radians(3);dx=R0*(cos(a)+sin(a))/sqrt(2);sm=R0*sin(a)*sqrt(2)
C=np.array([S[0]+dx,S[1]+dx,40.])
def run(rot,noverbose=True):
    ms=[];own=[]
    for i,b in enumerate(d['bodies']):
        s=d['shapes'][b['shape']]
        v=arr(s['positions'],np.float32).reshape(-1,3).astype(float); f=arr(s['indices'],np.uint32).reshape(-1,3)
        M=np.array(b['matrix'],float).reshape(4,4).T
        v=v@M[:3,:3].T+M[:3,3]
        n=b['file']
        if any(k in n for k in('crystal','pad','soft_sheet','window_glass')):
            c,s_=cos(radians(rot)),sin(radians(rot)); q=v-C; v=np.stack([c*q[:,0]-s_*q[:,1],s_*q[:,0]+c*q[:,1],q[:,2]],1)+C
        ms.append((v,f));own+= [i]*len(f)
    V=[];F=[];o=0
    for v,f in ms: V.append(v);F.append(f+o);o+=len(v)
    m=trimesh.Trimesh(np.vstack(V),np.vstack(F),process=False); own=np.array(own)
    from trimesh.ray.ray_triangle import RayMeshIntersector as RT
    try:
        from trimesh.ray.ray_pyembree import RayMeshIntersector as RT
    except Exception: pass
    rt=RT(m)
    fl=[b['file'] for b in d['bodies']]
    def kind(i):
        n=fl[i]
        if 'window_glass' in n: return .043
        if n.startswith('crystal.') : return .20
        if n.startswith('splitter'): return .043
        if n.startswith('mirror.'): return -1
        if n.startswith('lens.'): return 0.
        return None
    # start grid just before the splitter
    P=[];
    for y in np.linspace(-5,5,9):
        for z in np.linspace(-5,5,9):
            if y*y+z*z<=26: P.append([-75,S[1]+y+.0137,40+z+.0271])
    P=np.array(P); D=np.tile([1.,0,0],(len(P),1)); W=np.ones(len(P))/len(P); path=np.array(['']*len(P),dtype=object)
    out={}
    nd=np.array([1,-1,0])/sqrt(2)  # splitter diagonal normal: +x goes to +y
    for it in range(60):
        if not len(P): break
        loc,ri,ti=rt.intersects_location(P,D,multiple_hits=False)
        t=np.full(len(P),np.inf); tri=np.full(len(P),-1)
        t[ri]=((loc-P[ri])*D[ri]).sum(1); tri[ri]=ti
        # splitter diagonal
        dn=D@nd; tt=np.where(abs(dn)>1e-9,((S-P)@nd)/np.where(abs(dn)<1e-9,1,dn),np.inf)
        hp=P+D*np.where(np.isfinite(tt),tt,0)[:,None]
        ins=(tt>1e-3)&(abs(hp-S).max(1)<7.5)&(tt<t)
        nP=[];nD=[];nW=[];nT=[]
        def add(p,dd,w,tg):
            if w*len(P0)>2e-4: nP.append(p+dd*2e-3);nD.append(dd);nW.append(w);nT.append(tg)
        for k in range(len(P)):
            if ins[k]:
                p=hp[k]; r=D[k]-2*(D[k]@nd)*nd
                add(p,D[k],W[k]/2,path[k]+'t');add(p,r,W[k]/2,path[k]+'r');continue
            if tri[k]<0: 
                key=('ESCAPE',path[k]); out.setdefault(key,[0,[]]); out[key][0]+=W[k]; out[key][1].append((P[k],D[k])); continue
            i=own[tri[k]]; p=P[k]+D[k]*t[k]; kd=kind(i); n=m.face_normals[tri[k]]
            if kd is None:
                key=(names[i],path[k]); out.setdefault(key,[0,[]]); out[key][0]+=W[k]; out[key][1].append((p,D[k])); continue
            r=D[k]-2*(D[k]@n)*n
            if kd==-1: add(p,r,W[k]*.95,path[k]+'M')
            else:
                add(p,D[k],W[k]*(1-kd),path[k])
                if kd>0: add(p,r,W[k]*kd,path[k]+{.2:'c'}.get(kd,'g' if 'glass' in fl[i] else 's'))
        P=np.array(nP);D=np.array(nD);W=np.array(nW);path=np.array(nT,dtype=object)
        if len(P)>200000: print("many"); break
    out[("LEFT","")]=[W.sum() if len(P) else 0,[(np.zeros(3),0)]]
    return out
P0=range(49)
if __name__=='__main__':
    print([b['file'] for b in d['bodies']][:6], names[:4])
    rots=[float(x) for x in sys.argv[1:]] or range(-5,6)
    for rot in rots:
        o=run(rot); agg={}
        for (n,p),(w,l) in o.items():
            g=agg.setdefault(n,[0,[],set()]); g[0]+=w; g[1]+=l; g[2].add(p)
        print('== box',rot,'deg; total',round(sum(g[0] for g in agg.values()),3))
        for n,(w,l,ps) in sorted(agg.items(),key=lambda x:-x[1][0]):
            pts=np.array([q[0] for q in l])
            print('  %-26s %7.3f %%'%(n,100*w),'x %.0f..%.0f y %.0f..%.0f z %.0f..%.0f'%tuple(np.stack([pts.min(0),pts.max(0)],1).ravel()),sorted(ps,key=len)[:4])
