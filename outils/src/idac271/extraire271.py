# Inventaire 2.31 → 2.71 : la 2.71 a un nouveau pak de base (non chiffré) + un patch _0_P chiffré (même clé que la 2.31).
# Référence = jeu 2.31 (base 2.10 + patch 2.31). Extrait les textures d'interface et de BD nouvelles ou modifiées.
import json, sys, os, numpy as np, collections
sys.path.insert(0, r'@RACINE@\idac271'); sys.path.insert(0, r'@RACINE@\idac150\outils-pak')
from tex import decode; from pakc import PakC, Jeu
os.chdir(r'@RACINE@\idac271')
J = '@JEU@/%s/App/App/DAC/WindowsNoEditor/GameProject/Content/Paks'
cle = open('clef.txt').read().strip()
A = Jeu(J % '2.31', cle)
Bb = PakC(J % '2.71' + '/GameProject-WindowsNoEditor.pak', cle); Bp = PakC(J % '2.71' + '/GameProject-WindowsNoEditor_0_P.pak', cle)
ref = {n: v[1] for n, v in json.load(open('../idac210/index-210.json')).items()}
ref.update({n: v[1] for n, v in json.load(open('../idac231/index-231-patch.json')).items()})
h = dict(Bb.h); h.update(Bp.h)
src = lambda n: Bp if n in Bp.ents else Bb
json.dump({n: [('patch' if n in Bp.ents else 'base'), h[n]] for n in h}, open('index-271.json', 'w'))
st = collections.Counter()
for n in h: st[('/'.join(n.split('/')[3:5]), 'nouveau' if n not in ref else ('identique' if ref[n] == h[n] else 'modifié'))] += 1
st2 = collections.Counter(('/'.join(n.split('/')[3:5]), 'supprimé') for n in ref if n not in h)
st.update(st2)
json.dump({'%s|%s' % k: v for k, v in sorted(st.items())}, open('stats-271.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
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
            o = decode(A.get(n), A.get(base + '.ubulk') if base + '.ubulk' in A.ents else None)[0]
            statut = 'pixels identiques' if o.size == im.size and np.array_equal(np.array(o.convert('RGBA')), np.array(im.convert('RGBA'))) else 'modifié'
        except Exception: statut = 'modifié'
    png = base[len(pre):].replace('/', '__') + '.png'
    if statut != 'pixels identiques': im.save(os.path.join(cat, 'in-nouveau', png))
    res[cat][png] = [base, statut]
json.dump(res, open('textures-271.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
for c in res: print(c, collections.Counter(v[1] for v in res[c].values()))
print('erreurs', len(err), err[:5])
