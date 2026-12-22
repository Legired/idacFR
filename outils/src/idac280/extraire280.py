# Inventaire 2.71 → 2.80 : même pak de base que la 2.71 (même taille), nouveau patch _0_P chiffré.
# Référence = jeu 2.71 (index-271.json). Extrait les textures d'interface et de BD nouvelles ou modifiées.
import json, sys, os, numpy as np, collections
sys.path.insert(0, r'@RACINE@\idac280'); sys.path.insert(0, r'@RACINE@\idac150\outils-pak')
from tex import decode; from pakc import PakC
os.chdir(r'@RACINE@\idac280')
J = '@JEU@/%s/App/App/DAC/WindowsNoEditor/GameProject/Content/Paks'
cle = open('clef.txt').read().strip()
Ab = PakC(J % '2.71' + '/GameProject-WindowsNoEditor.pak', cle); Ap = PakC(J % '2.71' + '/GameProject-WindowsNoEditor_0_P.pak', cle)
Bb = PakC(J % '2.80' + '/GameProject-WindowsNoEditor.pak', cle); Bp = PakC(J % '2.80' + '/GameProject-WindowsNoEditor_0_P.pak', cle)
print('base identique (index) :', Ab.h == Bb.h)
ref = dict(Ab.h); ref.update(Ap.h)
h = dict(Bb.h); h.update(Bp.h)
src = lambda n: Bp if n in Bp.ents else Bb
srcA = lambda n: Ap if n in Ap.ents else Ab
json.dump({n: [('patch' if n in Bp.ents else 'base'), h[n]] for n in h}, open('index-280.json', 'w'))
st = collections.Counter()
for n in h: st[('/'.join(n.split('/')[3:5]), 'nouveau' if n not in ref else ('identique' if ref[n] == h[n] else 'modifié'))] += 1
st.update(collections.Counter(('/'.join(n.split('/')[3:5]), 'supprimé') for n in ref if n not in h))
json.dump({'%s|%s' % k: v for k, v in sorted(st.items())}, open('stats-280.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
def get(n): return src(n).get(n)
res = {'ui': {}, 'comic': {}}; err = []
for n in h:
    if not n.endswith('.uexp'): continue
    if n.startswith('GameProject/Content/IND/UI/'): cat, pre = 'ui', 'GameProject/Content/IND/UI/'
    elif n.startswith('GameProject/Content/IND/StoryDrama/Texture/'): cat, pre = 'comic', 'GameProject/Content/IND/StoryDrama/Texture/'
    else: continue
    base = n[:-5]; ks = [base + e for e in ('.uasset', '.uexp', '.ubulk')]
    if all(k in ref and ref[k] == h[k] for k in ks if k in h): continue
    d = get(n)
    if b'PF_' not in d: continue
    try: im = decode(d, get(base + '.ubulk') if base + '.ubulk' in h else None)[0]
    except Exception as e: err.append((n, repr(e)[:80])); continue
    statut = 'nouveau'
    if n in ref:
        try:
            o = decode(srcA(n).get(n), srcA(base + '.ubulk').get(base + '.ubulk') if base + '.ubulk' in ref else None)[0]
            statut = 'pixels identiques' if o.size == im.size and np.array_equal(np.array(o.convert('RGBA')), np.array(im.convert('RGBA'))) else 'modifié'
        except Exception: statut = 'modifié'
    png = base[len(pre):].replace('/', '__') + '.png'
    if statut != 'pixels identiques': im.save(os.path.join(cat, 'in-nouveau', png))
    res[cat][png] = [base, statut]
json.dump(res, open('textures-280.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
for c in res: print(c, collections.Counter(v[1] for v in res[c].values()))
print('erreurs', len(err), err[:5])
