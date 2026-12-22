# 2.80 : textures nouvelles hors IND/UI et IND/StoryDrama/Texture, oubliées par extraire280.py (extension KANDO, Assets, Levels).
import json, sys, os, collections
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r'@RACINE@\idac271'); sys.path.insert(0, r'@RACINE@\idac150\outils-pak')
from tex import decode; from pakc import PakC
os.chdir(r'@RACINE@\idac280')
J = '@JEU@/%s/App/App/DAC/WindowsNoEditor/GameProject/Content/Paks'
cle = open(r'@RACINE@\idac271\clef.txt').read().strip()
P71 = PakC(J % '2.71' + '/GameProject-WindowsNoEditor_0_P.pak', cle); P80 = PakC(J % '2.80' + '/GameProject-WindowsNoEditor_0_P.pak', cle)
B = PakC(J % '2.80' + '/GameProject-WindowsNoEditor.pak', cle)
h71 = dict(B.h); h71.update(P71.h)
os.makedirs('exp/in', exist_ok=True); res = {}; err = []
PRE = 'GameProject/Content/'
for n in sorted(P80.ents):
    if not n.endswith('.uexp') or n.startswith(PRE + 'IND/UI/') or n.startswith(PRE + 'IND/StoryDrama/Texture/'): continue
    if n in h71 and h71[n] == P80.h[n]: continue
    base = n[:-5]; d = P80.get(n)
    if b'PF_' not in d or base + '.uasset' not in P80.ents: continue
    try: im, t = decode(d, P80.get(base + '.ubulk') if base + '.ubulk' in P80.ents else None)
    except Exception as e: err.append((n, repr(e)[:60])); continue
    png = base[len(PRE):].replace('/', '__') + '.png'; im.save('exp/in/' + png)
    res[png] = [base, 'nouveau' if n not in h71 else 'modifié', t['fmt'], list(im.size)]
json.dump(res, open('textures-280-exp.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print(len(res), collections.Counter('/'.join(v[0].split('/')[2:5]) for v in res.values())); print('erreurs', err)
