import json, sys, re
sys.stdout.reconfigure(encoding='utf-8'); sys.path.insert(0, r'@RACINE@\idac150\outils-pak')
from pak import Pak
from uprops import noms, parcourir, lire_fstring
import couleurs as CL
C = json.load(open('couleurs.json', encoding='utf-8')); C.update(json.load(open('couleurs-170-ajouts.json', encoding='utf-8')))
P = Pak(r'@JEU@\2.10\App\App\DAC\WindowsNoEditor\GameProject\Content\Paks\GameProject-WindowsNoEditor.pak')
JP = re.compile('[\u3040-\u30ff\u4e00-\u9fff]')
inconnus = {}; nf = 0
for n in [n for n in P.ents if n.startswith('GameProject/Content/IND/DataTable/') and n.endswith('.uexp') and ('olor' in n or 'DA_CarAsset' in n)]:
    nf += 1
    D = P.get(n)
    try: L, _ = parcourir(D, noms(P.get(n[:-5] + '.uasset')), 'DA_' not in n)
    except Exception as e: print('ERR', n, e); continue
    for pos, nm in L.chaines:
        s, e = lire_fstring(D, pos)
        if s and JP.search(s) and s not in C: inconnus.setdefault(s, n.split('/')[-1])
print('fichiers', nf, 'noms inconnus', len(inconnus))
dx = {}
try: dx = {r['ja']: r['fr'] for r in json.load(open('messages-150.json', encoding='utf-8')) if r['ns'] == 'CarDXColorName'}
except Exception: pass
prop = {}
for s, f in inconnus.items():
    try: t = CL.traduire(s, dx)
    except Exception: t = None
    prop[s] = t; print(repr(s), '->', repr(t), f)
json.dump(prop, open('@RACINE@/idac210/couleurs-210-proposees.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
