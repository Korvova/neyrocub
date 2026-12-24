import math,json
L=[];T=[];z=65
def seg(a,b,tag):
    d=[b[i]-a[i] for i in range(3)];n=math.sqrt(sum(x*x for x in d));L.append(' '.join('%.5f'%v for v in list(a)+[x/n for x in d]));T.append((tag,n))
def disc(n,r):
    for i in range(n): yield r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n)
for tag,a,b in [('laser>m1',(-166,130),(-294,130)),('m1>m2',(-296,128),(-296,2)),('m2>objective',(-294,0),(-279,0))]:
    for u,v in [(0,0)]+list(disc(12,1.5)):
        if a[1]==b[1]: seg((a[0],a[1]+u,z+v),(b[0],b[1]+u,z+v),tag)
        else: seg((a[0]+u,a[1],z+v),(b[0]+u,b[1],z+v),tag)
hs=[-18,-12,-6,0,6,12,18]
for y in [i*2.5 for i in range(-10,11)]:
    for h in hs:
        seg((-248.7,y*2.2/150,z+h*2.2/150),(-109,y*142/150,z+h*142/150),'pinhole>lens1'); seg((-93,y,z+h),(-78,y,z+h),'lens1>screen')
for i in range(12):
    y=-24+i*2.0
    for h in hs:
        for s in(-.019,0,.019):
            seg((-74,y,z+h),(y+12.3,y+s*(y+86),z+h),'word: screen>mirror')
        seg((y+12.3,y+.2,z+h),(y+12.3,-1.3,z+h),'word: mirror>glass')
        for s in(-.3,0,.3): seg((y+12.5,51.3,z+h),(y+12.5+s*15,66,z+h+s*15),'word: cube>trap')
for i in range(12):
    y=1.2+i*2.0+.6
    for h in hs:
        for s in(-.014,0,.014):
            seg((-74,y,z+h),(-25.3,y+s*49,z+h),'weights: screen>cube')
            y1=y+s*155;seg((25.3,y+s*99,z+h),(81,y1,z+h),'answer: cube>lens2')
        for u,v in [(0,0)]+list(disc(6,2.9)):
            seg((99,12.5+(y-12.5)*(240-99)/150+u*(99-90)/150,z+h*(240-99)/150),(221.5,12.5+(y-12.5)*(240-221.5)/150+u,z+h*(240-221.5)/150+v),'answer: lens2>camera')
open('rays.txt','w').write('\n'.join(L)+'\n');json.dump(T,open('tags.json','w'))
