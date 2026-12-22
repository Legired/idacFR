# Extension MF Ghost (IND/Expansion) de la 2.71 : oubliée par extraire271.py. Extrait toutes ses textures.
import json, sys, os, collections
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r'@RACINE@\idac271'); sys.path.insert(0, r'@RACINE@\idac150\outils-pak')
from tex import decode; from pakc import PakC
os.chdir(r'@RACINE@\idac271')
J = '@JEU@/2.71/App/App/DAC/WindowsNoEditor/GameProject/Content/Paks'
cle = open('clef.txt').read().strip()
Bp = PakC(J + '/GameProject-WindowsNoEditor_0_P.pak', cle)
PRE = 'GameProject/Content/IND/Expansion/'
os.makedirs('exp/in', exist_ok=True)
res = {}; err = []
for n in sorted(Bp.ents):
    if not (n.startswith(PRE) and n.endswith('.uexp')): continue
    base = n[:-5]
    if base + '.uasset' not in Bp.ents: continue
    d = Bp.get(n)
    if b'PF_' not in d: continue
    try: im, t = decode(d, Bp.get(base + '.ubulk') if base + '.ubulk' in Bp.ents else None)
    except Exception as e: err.append((n, repr(e)[:80])); continue
    png = base[len(PRE):].replace('/', '__') + '.png'
    im.save('exp/in/' + png); res[png] = [base, 'nouveau', t['fmt'], list(im.size)]
json.dump(res, open('textures-271-exp.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print(len(res), collections.Counter('/'.join(v[0].split('/')[4:6]) for v in res.values()))
print('erreurs', err)
