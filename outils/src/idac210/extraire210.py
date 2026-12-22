# Extrait les textures nouvelles ou modifiées de la 2.10 (interface et BD), en sautant celles dont les pixels n'ont pas changé
import json, sys, os, numpy as np
sys.path.insert(0, r'@RACINE@\idac150\outils-pak')
from pak import Pak; from tex import decode
A = Pak(r'@JEU@\1.70\App\App\DAC\WindowsNoEditor\GameProject\Content\Paks\GameProject-WindowsNoEditor.pak')
B = Pak(r'@JEU@\2.10\App\App\DAC\WindowsNoEditor\GameProject\Content\Paks\GameProject-WindowsNoEditor.pak')
a = json.load(open('../idac170/index-170.json')); b = json.load(open('index-210.json'))
def img(P, n):
    u = P.get(n); ub = P.get(n[:-5] + '.ubulk') if n[:-5] + '.ubulk' in P.ents else None
    return decode(u, ub)[0]
res = {'ui': {}, 'comic': {}}; err = []
for n in b:
    if not n.endswith('.uexp'): continue
    if n.startswith('GameProject/Content/IND/UI/'): cat, pre = 'ui', 'GameProject/Content/IND/UI/'
    elif n.startswith('GameProject/Content/IND/StoryDrama/Texture/'): cat, pre = 'comic', 'GameProject/Content/IND/StoryDrama/Texture/'
    else: continue
    base = n[:-5]; ks = [base + e for e in ('.uasset', '.uexp', '.ubulk')]
    if all(k in a and k in b and a[k] == b[k] for k in ks if k in b): continue
    d = B.get(n)
    if b'PF_' not in d: continue
    try: im = img(B, n)
    except Exception as e: err.append((n, repr(e)[:80])); continue
    statut = 'nouveau'
    if n in a:
        try:
            o = img(A, n)
            if o.size == im.size and np.array_equal(np.array(o.convert('RGBA')), np.array(im.convert('RGBA'))): statut = 'pixels identiques'
            else: statut = 'modifié'
        except Exception: statut = 'modifié'
    png = base[len(pre):].replace('/', '__') + '.png'
    if statut != 'pixels identiques': im.save(os.path.join(cat, 'in-nouveau', png))
    res[cat][png] = [base, statut]
json.dump(res, open('textures-210.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
import collections
for c in res: print(c, collections.Counter(v[1] for v in res[c].values()))
print('erreurs', len(err), err[:5])
