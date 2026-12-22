import sys,os,json,collections;sys.stdout.reconfigure(encoding='utf-8');sys.path.insert(0,'.')
from pak import Pak
from tex import decode
p=Pak('@JEU@/1.50/App/App/DAC/WindowsNoEditor/GameProject/Content/Paks/GameProject-WindowsNoEditor.pak')
C='@RACINE@/idac150/ui/carte.json'; c=json.load(open(C,encoding='utf-8')); vals=set(c.values())
new={}; bad=collections.Counter(); ok=0
for n in p.ents:
    if not n.endswith('.uexp') or not n.startswith('GameProject/Content/IND/UI/') or n in vals: continue
    nm=n.split('/')[-1]
    if not nm.startswith('T_') and '/Texture' not in n and '/texture' not in n: continue
    d=p.get(n)
    if b'PF_' not in d: continue
    try:
        ub=p.get(n[:-5]+'.ubulk') if n[:-5]+'.ubulk' in p.ents else None
        img,t=decode(d,ub)
    except Exception as e: bad[repr(e)[:60]]+=1; continue
    png=n[len('GameProject/Content/IND/UI/'):-5].replace('/','__')+'.png'
    img.save('@RACINE@/idac150/ui/in/'+png); new[png]=n; ok+=1
print('nouvelles',ok, bad.most_common(10))
c.update(new); json.dump(c,open(C,'w',encoding='utf-8'),ensure_ascii=False,indent=0)
open('@RACINE@/idac150/outils-pak/nouvelles.txt','w',encoding='utf-8').write('\n'.join(sorted(new)))
