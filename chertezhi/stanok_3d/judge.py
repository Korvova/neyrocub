import json
T=json.load(open('tags.json'));O=[l.split() for l in open('rays.txt.out') if l.strip() and not l.startswith('#')]
import collections;W={}
b=collections.OrderedDict()
for (t,n),o in zip(T,O):
    d=float(o[0].replace('Infinity','inf')); s=b.setdefault(t,[0,0]); s[1]+=1; s[0]+= d<n-.01; (d<n-.01) and W.__setitem__((t,o[4]),W.get((t,o[4]),0)+1)
print(len(T),len(O))
for t,(x,n) in b.items(): print(t,'blocked',x,'of',n)
print(W)
