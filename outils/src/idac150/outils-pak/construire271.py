# Pak français 2.71 : chaîne de construire231.py, sur la vue du jeu 2.71 (nouveau pak de base + patch _0_P chiffré).
# Textes : 1.50 + 1.70 + 2.10 + traductions-231.json ; locres 1.50 + diffs 1.70, 2.10, 2.31.
# Images : tout le jeu d'images 2.10, puis idac231/ui/valide et les 182 pages de BD 2.31.
# Textes : 1.50 + 1.70 + traductions-210.json ; locres 1.50 + diff 1.70 + diff 2.10.
# Couleurs : couleurs.json + 1.70 + 2.10. Images : idac210/ui/valide (reprises 1.70 + familles 2.10), BD 1.50 + 1.70 + 2.10.
import json, re, sys
sys.stdout.reconfigure(encoding='utf-8'); sys.path.insert(0, '.')
from connu import charger, regle2
from pak import locres_build, write_pak, Pak
import textures
I7 = '@RACINE@/idac170/'; I2 = '@RACINE@/idac210/'; I3 = '@RACINE@/idac231/'; I = '@RACINE@/idac271/'
sys.path.insert(0, I)
from pakc import PakC
class Jeu:   # base 2.71 lue avec PakC (comme extraire271.py), patch _0_P par-dessus
    def __init__(s, d, cle):
        s.base = PakC(d + '/GameProject-WindowsNoEditor.pak', cle); s.patch = PakC(d + '/GameProject-WindowsNoEditor_0_P.pak', cle)
        s.ents = dict(s.base.ents); s.ents.update(s.patch.ents)
    def get(s, n): return s.patch.get(n) if n in s.patch.ents else s.base.get(n)
J = Jeu('@JEU@/2.71/App/App/DAC/WindowsNoEditor/GameProject/Content/Paks', open(I + 'clef.txt').read().strip())
textures.Pak = lambda path: J   # les textures se réencodent sur les fichiers du jeu 2.31
tr = charger(); cor = json.load(open('corrections.json', encoding='utf-8'))
for k, v in json.load(open('traductions-bytecode.json', encoding='utf-8')).items(): tr.setdefault(k, v)
for f in (I7 + 'traductions-170.json', I2 + 'traductions-210.json', I3 + 'traductions-231.json', I + 'traductions-271.json'):
    for k, v in json.load(open(f, encoding='utf-8')).items(): tr.setdefault(k, v)
def t(src):
    v = cor.get(src) or tr.get(src) or regle2(src)
    return v.replace('\\r', '\r').replace('\\n', '\n') if v else None
TAG = re.compile(r'\{[^}]*\}|<[^>]*>')
E = {}; bad = []; manque = []
def add(ns, k, src, fr):
    if ns + '|' + k in cor: fr = cor[ns + '|' + k].replace('\\r', '\r').replace('\\n', '\n')
    if fr is None:
        if re.search(r'[\u3040-\u30ff\u4e00-\u9fff]', src): manque.append(src)
        return
    if sorted(TAG.findall(src)) != sorted(TAG.findall(fr)): bad.append((src, fr)); return
    E[(ns, k)] = (src, fr)
LD7 = json.load(open(I7 + 'locres-diff.json', encoding='utf-8')); LD2 = json.load(open(I2 + 'locres-diff.json', encoding='utf-8')); LD3 = json.load(open(I3 + 'locres-diff.json', encoding='utf-8')); LD = json.load(open(I + 'locres-diff.json', encoding='utf-8'))
modif = {(ns, k): ja2 for ns, k, ja1, ja2 in LD7['modifiees']}
for ns, k, ja in LD7['nouvelles']: modif[(ns, k)] = ja
for ns, k, ja1, ja2 in LD2['modifiees']: modif[(ns, k)] = ja2
for ns, k, ja in LD2['nouvelles']: modif[(ns, k)] = ja
for ns, k, ja1, ja2 in LD3['modifiees']: modif[(ns, k)] = ja2
for ns, k, ja in LD3['nouvelles']: modif[(ns, k)] = ja
for ns, k, ja1, ja2 in LD['modifiees']: modif[(ns, k)] = ja2
for r in json.load(open('messages-150.json', encoding='utf-8')):
    if (r['ns'], r['key']) in modif: continue
    add(r['ns'], r['key'], r['ja'], cor.get(r['ja'], r['fr']).replace('\\r', '\r').replace('\\n', '\n'))
for (ns, k), ja in modif.items(): add(ns, k, ja, t(ja))
for ns, k, ja in LD['nouvelles']: add(ns, k, ja, t(ja))
for ns, k, src in json.load(open(I + 'ftext-271.json', encoding='utf-8'))['texts']: add(ns, k, src, t(src))
D = json.load(open(I + 'ftext3-271.json', encoding='utf-8'))
for ns, k, src, f in D['ftext']:
    if not re.search(r'[\x00-\x08\x0b\x0c\x0e-\x1f]', src): add(ns, k, src, t(src))
for ns, k, src, f in json.load(open(I + 'ftext4-bytecode-271.json', encoding='utf-8')):
    if (ns, k) not in E and not re.search(r'[\x00-\x08\x0b\x0c\x0e-\x1f]', src): add(ns, k, src, t(src))
MAXL = 38
def couper(fr):
    mots = fr.replace('\r\n', ' ').replace('\n', ' ').split(); tot = len(' '.join(mots))
    if tot <= MAXL: return ' '.join(mots)
    import math
    for n in range(math.ceil(tot / MAXL), 6):
        cible = tot / n; L = []; cur = ''
        for w in mots:
            if cur and (len(cur) + 1 + len(w) > MAXL or (len(L) < n - 1 and len(cur) + 1 + len(w) / 2 > cible)): L.append(cur); cur = w
            else: cur = (cur + ' ' + w).strip()
        L.append(cur)
        if len(L) <= n and all(len(x) <= MAXL for x in L): return '\r\n'.join(L)
    return '\r\n'.join(L)
for ns, k, src in D['st']:
    fr = t(src)
    if fr and ns.startswith(('story_RT',)): fr = couper(fr)
    add(ns, k, src, fr)
um = sorted(set(manque))
print('entrées', len(E), 'balises refusées', len(bad), 'textes japonais sans traduction', len(um))
for b in bad[:10]: print('BALISE', repr(b))
json.dump(um, open(I + 'pak-textes-sans-traduction.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
loc = locres_build(E)
F = {'GameProject/Content/Localization/Game/ja/Game.locres': loc, 'GameProject/Content/Localization/Game/en/Game.locres': loc}
from uprops import remplacer
p = J; C = json.load(open('couleurs.json', encoding='utf-8'))
C.update(json.load(open('couleurs-170-ajouts.json', encoding='utf-8'))); C.update(json.load(open('couleurs-210-ajouts.json', encoding='utf-8'))); C.update(json.load(open('couleurs-231-ajouts.json', encoding='utf-8'))); C.update(json.load(open('couleurs-271-ajouts.json', encoding='utf-8'))); nc = 0; nf = 0
for n in [n for n in p.ents if n.startswith('GameProject/Content/IND/DataTable/') and n.endswith('.uexp') and ('olor' in n or 'DA_CarAsset' in n)]:
    try: ua, ue, k = remplacer(p.get(n[:-5] + '.uasset'), p.get(n), C, 'DA_' not in n)
    except ValueError as e: print('COULEURS: fichier laissé d''origine', n.split('/')[-1], str(e)[:120]); continue
    if k: F[n[:-5] + '.uasset'] = ua; F[n] = ue; nc += k; nf += 1
print('noms de couleurs remplacés', nc, 'dans', nf, 'fichiers')

T, b1 = textures.construire(I7 + 'comic/carte.json', '@RACINE@/idac150/comic/final', '@RACINE@/idac150/comic/in')
print('BD reprises 1.50', len(T) // 2, 'échecs', len(b1)); [print(x) for x in b1[:10]]; F.update(T)
T, b2 = textures.construire(I7 + 'carte-pak-comic.json', I7 + 'comic/valide-bd', I7 + 'comic/in-nouveau')
print('BD reprises 1.70', len(T) // 2, 'échecs', len(b2)); [print(x) for x in b2[:10]]; F.update(T)
T, b3 = textures.construire(I2 + 'comic/carte-valide-bd.json', I2 + 'comic/valide-bd', I2 + 'comic/in-nouveau')
print('BD nouvelles 2.10', len(T) // 2, 'échecs', len(b3)); [print(x) for x in b3[:10]]; F.update(T)
T, b4 = textures.construire(I2 + 'ui/carte-reprises-170.json', I2 + 'ui/valide', I7 + 'ui/in')
print('textures interface reprises 1.70', len(T) // 2, 'échecs', len(b4)); [print(x) for x in b4[:20]]; F.update(T)
T, b6 = textures.construire(I2 + 'ui/carte-reprises-150.json', I2 + 'ui/valide', '@RACINE@/idac150/ui/in')
print('textures interface reprises 1.50 (rattrapage)', len(T) // 2, 'échecs', len(b6)); [print(x) for x in b6[:20]]; F.update(T)
T, b5 = textures.construire(I2 + 'ui/carte-valide.json', I2 + 'ui/valide', I2 + 'ui/in')
print('textures interface 2.10', len(T) // 2, 'échecs', len(b5)); [print(x) for x in b5[:20]]; F.update(T)
# (16/12) textures déplacées par Sega en 2.31 (Result/Texture/Round -> Common/RoundNum/Texture_Big), pixels identiques : version française reprise
T, bd = textures.construire(I3 + 'ui/carte-deplaces.json', I2 + 'ui/valide', '@RACINE@/idac150/ui/in')
print('textures déplacées en 2.31', len(T) // 2, 'échecs', len(bd)); [print(x) for x in bd[:20]]; F.update(T)
T, b7 = textures.construire(I3 + 'comic/carte-valide-bd.json', I3 + 'comic/final-nouveau', I3 + 'comic/in-nouveau')
print('BD nouvelles 2.31', len(T) // 2, 'échecs', len(b7)); [print(x) for x in b7[:10]]; F.update(T)
T, b8 = textures.construire(I3 + 'ui/carte-valide.json', I3 + 'ui/valide', I3 + 'ui/in')
print('textures interface 2.31', len(T) // 2, 'échecs', len(b8)); [print(x) for x in b8[:20]]; F.update(T)
T, b9 = textures.construire(I + 'comic/carte-valide-bd.json', I + 'comic/final-nouveau', I + 'comic/in-nouveau')
print('BD nouvelles 2.71', len(T) // 2, 'échecs', len(b9)); [print(x) for x in b9[:10]]; F.update(T)
T, b10 = textures.construire(I + 'ui/carte-valide.json', I + 'ui/valide', I + 'ui/in')
print('textures interface 2.71', len(T) // 2, 'échecs', len(b10)); [print(x) for x in b10[:20]]; F.update(T)
# images que Sega a modifiées dans cette version sans qu'on les ait refaites : l'ancienne traduction (autre contenu) ne doit pas les remplacer
TXV = json.load(open(I + 'textures-271.json', encoding='utf-8')); refaits = set(json.load(open(I + 'ui/carte-valide.json', encoding='utf-8')).values()) | set(json.load(open(I + 'comic/carte-valide-bd.json', encoding='utf-8')).values())
ex = [p for c in TXV.values() for p, st in c.values() if st == 'modifié' and p not in refaits and p + '.uexp' in F]
for p in ex: F.pop(p + '.uexp', None); F.pop(p + '.uasset', None)
print('anciennes traductions retirées (image modifiée par Sega)', len(ex)); [print(' ', p) for p in ex]
write_pak('IDAC-FR-271_99_P.pak', F)
print('fichiers dans le pak', len(F))
