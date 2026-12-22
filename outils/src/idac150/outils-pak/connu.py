# table ja -> fr de tout ce qui est déjà traduit
import json,glob,sys
sys.path.insert(0,'.')
from regles2 import regle2
def charger():
    tr=json.load(open('table-ftext-150.json',encoding='utf-8'))
    for r in json.load(open('messages-150.json',encoding='utf-8')): tr.setdefault(r['ja'],r['fr'])
    for lot,fichiers in (('a-traduire2.json','ft2/*.txt'),('a-traduire3.json','ft3/*.txt')):
        try: L=json.load(open(lot,encoding='utf-8'))
        except FileNotFoundError: continue
        for f in glob.glob(fichiers):
            for l in open(f,encoding='utf-8').read().splitlines():
                if l:
                    i,t=l.split('|',1); tr[L[int(i)]['ja']]=t.replace('\\r','\r').replace('\\n','\n')
    return tr
