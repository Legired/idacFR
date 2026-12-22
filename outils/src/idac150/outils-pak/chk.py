import json,re,sys
sys.stdout.reconfigure(encoding='utf-8'); sys.path.insert(0,'.')
from connu import charger, regle2
tr=charger(); cor=json.load(open('corrections.json',encoding='utf-8'))
t=lambda s: cor.get(s) or tr.get(s) or regle2(s)
srcs=[]
for r in json.load(open('messages-150.json',encoding='utf-8')): srcs.append(('msg',r['ns'],r['key'],r['ja']))
for ns,k,s in json.load(open('ftext-150.json',encoding='utf-8'))['texts']: srcs.append(('ft',ns,k,s))
D=json.load(open('ftext3-150.json',encoding='utf-8'))
for ns,k,s,f in D['ftext']: srcs.append(('ft3',ns,k,s))
for ns,k,s in D['st']: srcs.append(('st',ns,k,s))
for w in sys.argv[1:]:
    print('==',w)
    n=0
    for typ,ns,k,s in srcs:
        if w in s:
            n+=1
            if n<=6: print(' ',typ,ns[:40],k[:30],repr(s[:40]),'->',repr((t(s) or '')[:40]))
    print('  total',n)
