# 3.00 : textures nouvelles ou modifiées hors IND/UI et IND/StoryDrama/Texture, oubliées par extraire300.py
# (extensions 03_SOZO, 04_TAIKEN, Common, Assets…). Référence = jeu 2.80 (base + patch).
import json, sys, os, collections
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r'@RACINE@\idac300'); sys.path.insert(0, r'@RACINE@\idac150\outils-pak')
from tex import decode; from pakc import PakC
os.chdir(r'@RACINE@\idac300')
J = '@JEU@/%s/App/App/DAC/WindowsNoEditor/GameProject/Content/Paks'
cle = open('clef.txt').read().strip()
Ab = PakC(J % '2.80' + '/GameProject-WindowsNoEditor.pak', cle); Ap = PakC(J % '2.80' + '/GameProject-WindowsNoEditor_0_P.pak', cle)
B = PakC(J % '3.00' + '/GameProject-WindowsNoEditor.pak', cle)
ref = dict(Ab.h); ref.update(Ap.h)
os.makedirs('exp/in', exist_ok=True); res = {}; err = []; PRE = 'GameProject/Content/'
for n in sorted(B.ents):
    if not n.endswith('.uexp') or n.startswith(PRE + 'IND/UI/') or n.startswith(PRE + 'IND/StoryDrama/Texture/'): continue
    if n in ref and ref[n] == B.h[n]: continue
    base = n[:-5]
    if base + '.uasset' not in B.ents: continue
    d = B.get(n)
    if b'PF_' not in d: continue
    try: im, t = decode(d, B.get(base + '.ubulk') if base + '.ubulk' in B.ents else None)
    except Exception as e: err.append(n); continue
    png = base[len(PRE):].replace('/', '__') + '.png'; im.save('exp/in/' + png)
    res[png] = [base, 'nouveau' if n not in ref else 'modifié', t['fmt'], list(im.size)]
json.dump(res, open('textures-300-exp.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print(len(res), collections.Counter('/'.join(v[0].split('/')[2:5]) for v in res.values()))
print('non décodées', len(err), collections.Counter('/'.join(n.split('/')[2:5]) for n in err))
