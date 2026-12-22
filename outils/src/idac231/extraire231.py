# Inventaire 2.10 → 2.31 : le pak de base 2.31 est identique à celui de la 2.10 ; tout ce qui change est dans le patch _0_P (chiffré).
# Extrait les textures d'interface et de BD nouvelles ou modifiées, en sautant celles dont les pixels n'ont pas changé.
import json, sys, os, numpy as np, collections
sys.path.insert(0, r'@RACINE@\idac231'); sys.path.insert(0, r'@RACINE@\idac150\outils-pak')
from pak import Pak; from tex import decode; from pakc import PakC
os.chdir(r'@RACINE@\idac231')
A = Pak(r'@JEU@\2.10\App\App\DAC\WindowsNoEditor\GameProject\Content\Paks\GameProject-WindowsNoEditor.pak')
B = PakC(r'@JEU@\2.31\App\App\DAC\WindowsNoEditor\GameProject\Content\Paks\GameProject-WindowsNoEditor_0_P.pak', open('clef.txt').read().strip())
a = json.load(open('../idac210/index-210.json'))
idx = {n: [B.ents[n][2], B.h[n]] for n in B.ents}; json.dump(idx, open('index-231-patch.json', 'w'))
st = collections.Counter()
for n in idx: st[('/'.join(n.split('/')[3:5]), 'nouveau' if n not in a else ('identique' if a[n][1] == idx[n][1] else 'modifié'))] += 1
json.dump({'%s|%s' % k: v for k, v in st.items()}, open('stats-patch.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
def img(P, n):
    u = P.get(n); ub = P.get(n[:-5] + '.ubulk') if n[:-5] + '.ubulk' in P.ents else None
    return decode(u, ub)[0]
res = {'ui': {}, 'comic': {}}; err = []
for n in idx:
    if not n.endswith('.uexp'): continue
    if n.startswith('GameProject/Content/IND/UI/'): cat, pre = 'ui', 'GameProject/Content/IND/UI/'
    elif n.startswith('GameProject/Content/IND/StoryDrama/Texture/'): cat, pre = 'comic', 'GameProject/Content/IND/StoryDrama/Texture/'
    else: continue
    base = n[:-5]; ks = [base + e for e in ('.uasset', '.uexp', '.ubulk')]
    if all(k in a and a[k][1] == idx[k][1] for k in ks if k in idx): continue
    d = B.get(n)
    if b'PF_' not in d: continue
    try: im = decode(d, B.get(base + '.ubulk') if base + '.ubulk' in B.ents else (A.get(base + '.ubulk') if base + '.ubulk' in A.ents else None))[0]
    except Exception as e: err.append((n, repr(e)[:80])); continue
    statut = 'nouveau'
    if n in a:
        try:
            o = img(A, n)
            statut = 'pixels identiques' if o.size == im.size and np.array_equal(np.array(o.convert('RGBA')), np.array(im.convert('RGBA'))) else 'modifié'
        except Exception: statut = 'modifié'
    png = base[len(pre):].replace('/', '__') + '.png'
    if statut != 'pixels identiques': im.save(os.path.join(cat, 'in-nouveau', png))
    res[cat][png] = [base, statut]
json.dump(res, open('textures-231.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
for c in res: print(c, collections.Counter(v[1] for v in res[c].values()))
print('erreurs', len(err), err[:5])
