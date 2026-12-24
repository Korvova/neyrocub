import math,random,sys,json
random.seed(1)
L=[];T=[]
def seg(a,b,tag):
    d=[b[i]-a[i] for i in range(3)];n=math.sqrt(sum(x*x for x in d));d=[x/n for x in d]
    L.append(' '.join('%.5f'%v for v in a+d));T.append((tag,n))
def disc(n,r):
    for i in range(n):
        a=2*math.pi*i/n; yield r*math.cos(a),r*math.sin(a)
z=65
thin=[('laser>splitter',(-166,130),(-231,130)),('splitter>m1',(-236,130),(-294,130)),('m1>m2',(-296,128),(-296,2)),('m2>objective',(-294,0),(-279,0)),
 ('splitter>m3',(-232,132),(-232,183)),('m3>m4',(-230,185),(267,185)),('m4>objective2',(269,183),(269,79))]
for tag,a,b in thin:
    for u,v in [(0,0)]+list(disc(12,1.5)):
        if a[1]==b[1]: seg([a[0],a[1]+u,z+v],[b[0],b[1]+u,z+v],tag)
        else: seg([a[0]+u,a[1],z+v],[b[0]+u,b[1],z+v],tag)
page=[(y,h) for y in [i*2.5 for i in range(-10,11)] for h in [-18,-12,-6,0,6,12,18]]
f=(-250.9,0,z)
for y,h in page:
    seg([f[0]+2.2,y*2.2/150,z+h*2.2/150],[-109,y*142/150,z+h*142/150],'pinhole>lens1')
    seg([-93,y,z+h],[-78,y,z+h],'lens1>screen')
    for ddy in(-2.2,0,2.2): seg([-74,y,z+h],[66,y+ddy*140/150,z+h+ddy*140/150],'screen>lens2')
    for u in(-1.4,0,1.4):
        for v in(-1.9,0,1.9):
            # leaves lens at -> parallel bundle to the place, slope -y/150
            x0,x1=82,220
            seg([x0,u-y*(x0-224)/150*1.0,z+v-h*(x0-224)/150],[x1,u-y*(x1-224)/150,z+v-h*(x1-224)/150],'lens2>plate')
            if y>=0:
                x0,x1=229,292; seg([x0,u-y*(x0-224)/150,z+v-h*(x0-224)/150],[x1,u-y*(x1-224)/150,z+v-h*(x1-224)/150],'plate>camera')
# side beam cone: focus just past objective 2 tip
fy=62-10-.6
for u,v in list(disc(24,.21))+list(disc(12,.1)):
    s=fy-0
    seg([269+u*.8,fy-.8,z+v*.8],[269+u*(fy-3),3,z+v*(fy-3)],'objective2>combiner')
# after reflection toward camera
for u,v in list(disc(24,.21))+list(disc(12,.1)):
    y0=-u*fy*0+0
    seg([271+2,u*(fy+4),z+v*(fy+4)],[293,u*(fy+24),z+v*(fy+24)],'combiner>camera(side)')
    seg([269+u*(fy+4),-4,z+v*(fy+4)],[269+u*(fy+60),-60,z+v*(fy+60)],'combiner>trap')
open('rays.txt','w').write('\n'.join(L)+'\n');json.dump(T,open('tags.json','w'))
