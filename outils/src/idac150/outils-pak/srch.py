import sys;sys.stdout.reconfigure(encoding='utf-8');sys.path.insert(0,'.')
from pak import Pak
p=Pak('@JEU@/1.50/App/App/DAC/WindowsNoEditor/GameProject/Content/Paks/GameProject-WindowsNoEditor.pak')
W=sys.argv[1:]; P=[(w,w.encode('utf-16le')) for w in W]
for n in p.ents:
    if not (n.endswith('.uexp') or n.endswith('.uasset')): continue
    if '/Assets/' in n or '/Levels/' in n or '/Sound/' in n or 'Nature_' in n or '/StoryDrama/' in n: continue
    d=p.get(n)
    for w,b in P:
        c=d.count(b)
        if c: print(w,c,n.replace('GameProject/Content/',''))
