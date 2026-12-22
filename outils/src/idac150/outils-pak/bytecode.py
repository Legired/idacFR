# Inventaire des chaînes japonaises écrites en dur dans le code des blueprints (EX_UnicodeStringConst = 0x34)
import sys,re,json;sys.stdout.reconfigure(encoding='utf-8');sys.path.insert(0,'.')
from pak import Pak
p=Pak('@JEU@/1.50/App/App/DAC/WindowsNoEditor/GameProject/Content/Paks/GameProject-WindowsNoEditor.pak')
res=[]
pat=re.compile(rb'\x34((?:[\x00-\xff][\x30-\x9f]|[\x20-\x7e]\x00|[\x00-\xff]\xff)+?)\x00\x00',re.S)
for n in p.ents:
    if not n.endswith('.uexp') or '/Debug/' in n or 'Test' in n: continue
    d=p.get(n)
    for m in re.finditer(rb'\x34',d):
        i=m.start()+1
        if i%1: pass
        j=i
        while j+1<len(d) and d[j:j+2]!=b'\x00\x00' and j-i<400: j+=2
        if j-i<2 or j-i>=400: continue
        try: s=d[i:j].decode('utf-16le')
        except: continue
        if re.search('[\u3040-\u30ff\u4e00-\u9fff]',s) and not re.search('[\x00-\x1f\ue000-\uffff]',s):
            res.append([n.split('/')[-1],i,s])
json.dump(res,open('bytecode-ja.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
print(len(res)); import collections
for s,c in collections.Counter(r[2] for r in res).most_common(80): print(c,s)
