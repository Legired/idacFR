import sys,re,json
sys.path.insert(0,'.')
from pak import Pak
P='@JEU@/1.50/App/App/DAC/WindowsNoEditor/GameProject/Content/Paks/GameProject-WindowsNoEditor.pak'
mots=json.load(open(sys.argv[1],encoding='utf-8'))
p=Pak(P); res={m:[] for m in mots}
pats=[(m,m.encode('utf-16le'),m.encode('utf-8')) for m in mots]
for n,e in p.ents.items():
    if not n.endswith(('.uexp','.uasset','.umap','.locres','.ini','.json','.csv')) or e[2]>30_000_000: continue
    if '/Content/IND/' in n:
        b=n.split('/Content/IND/')[1].split('/')[-1]
        if re.match(r'(T|SM|SK|MI|M|MF|PS|NS|TX)_',b): continue
    d=p.get(n)
    for m,u,a in pats:
        if u in d or (a in d and m.isascii()):
            if len(res[m])<8: res[m].append(n)
json.dump(res,open('cherche-res.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
