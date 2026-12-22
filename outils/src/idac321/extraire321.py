# Inventaire 3.00 -> 3.21 : TOUTES les textures nouvelles ou modifiées (interface, BD, extensions, autres), pas seulement IND/UI
# (leçon des extensions oubliées en 2.71 / 2.80 / 3.00). 3.21 = pak de base + patch _0_P (chemin App/DAC, pas App/App/DAC).
import json, sys, os, numpy as np, collections
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r'@RACINE@\idac321'); sys.path.insert(0, r'@RACINE@\idac150\outils-pak')
from tex import decode; from pakc import PakC
os.chdir(r'@RACINE@\idac321')
cle = open('clef.txt').read().strip()
class Deux:
    def __init__(s, base, patch):
        s.b, s.p = base, patch; s.ents = dict(base.ents); s.ents.update(patch.ents if patch else {})
        s.h = dict(base.h); s.h.update(patch.h if patch else {})
    def get(s, n): return s.p.get(n) if s.p and n in s.p.ents else s.b.get(n)
J = '@JEU@/3.21/App/DAC/WindowsNoEditor/GameProject/Content/Paks'
B = Deux(PakC(J + '/GameProject-WindowsNoEditor.pak', cle), PakC(J + '/GameProject-WindowsNoEditor_0_P.pak', cle))
A = Deux(PakC('@JEU@/3.00/App/App/DAC/WindowsNoEditor/GameProject/Content/Paks/GameProject-WindowsNoEditor.pak', cle), None)
vides = [n for n in B.p.ents if B.h.get(n) is not None and len(B.p.get(n)) == 0] if False else []
json.dump({n: B.h[n] for n in B.h}, open('index-321.json', 'w'))
st = collections.Counter()
for n in B.h: st[('/'.join(n.split('/')[2:5]), 'nouveau' if n not in A.h else ('identique' if A.h[n] == B.h[n] else 'modifié'))] += 1
st.update(collections.Counter(('/'.join(n.split('/')[2:5]), 'supprimé') for n in A.h if n not in B.h))
json.dump({'%s|%s' % k: v for k, v in sorted(st.items())}, open('stats-321.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
PRE = 'GameProject/Content/'
def cat(n):
    if n.startswith(PRE + 'IND/UI/'): return 'ui', PRE + 'IND/UI/'
    if n.startswith(PRE + 'IND/StoryDrama/Texture/'): return 'comic', PRE + 'IND/StoryDrama/Texture/'
    if '/StoryDrama/' in n and '/comic/' in n: return 'comic-exp', PRE
    if n.startswith(PRE + 'IND/Expansion/'): return 'exp', PRE
    return 'autres', PRE
res = collections.defaultdict(dict); err = []
for n in sorted(B.ents):
    if not n.endswith('.uexp'): continue
    base = n[:-5]; ks = [base + e for e in ('.uasset', '.uexp', '.ubulk')]
    if all(k in A.h and A.h[k] == B.h[k] for k in ks if k in B.h): continue
    d = B.get(n)
    if not d or b'PF_' not in d: continue
    c, pre = cat(n)
    try: im = decode(d, B.get(base + '.ubulk') if base + '.ubulk' in B.ents else None)[0]
    except Exception as e: err.append((n, repr(e)[:60])); continue
    statut = 'nouveau'
    if n in A.h:
        try:
            o = decode(A.get(n), A.get(base + '.ubulk') if base + '.ubulk' in A.ents else None)[0]
            statut = 'pixels identiques' if o.size == im.size and np.array_equal(np.array(o.convert('RGBA')), np.array(im.convert('RGBA'))) else 'modifié'
        except Exception: statut = 'modifié'
    png = base[len(pre):].replace('/', '__') + '.png'
    if statut != 'pixels identiques': os.makedirs(c + '/in-nouveau', exist_ok=True); im.save(c + '/in-nouveau/' + png)
    res[c][png] = [base, statut]
json.dump(res, open('textures-321.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
for c in res: print(c, collections.Counter(v[1] for v in res[c].values()))
print('non décodées', len(err), collections.Counter('/'.join(n.split('/')[2:5]) for n, _ in err))
print('supprimées (entrées vides du patch)', sum(1 for n in B.p.ents if n.endswith('.uexp') and n in B.p.h and len(B.p.get(n)) == 0))
