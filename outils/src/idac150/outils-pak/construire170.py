# Pak français 1.70 : même chaîne que construire.py (1.50), sur la base 1.70.
# Textes : traductions 1.50 (par texte japonais) + traductions-170.json ; locres 1.50 + clés nouvelles/modifiées 1.70.
# Couleurs : couleurs.json + couleurs-170-ajouts.json. Images : idac170/ui/valide, BD 1.50 reprises + 232 pages 1.70.
import json, re, sys
sys.stdout.reconfigure(encoding='utf-8'); sys.path.insert(0, '.')
from connu import charger, regle2
from pak import locres_build, write_pak, Pak
import textures
I = '@RACINE@/idac170/'
BASE170 = r'@JEU@\1.70\App\App\DAC\WindowsNoEditor\GameProject\Content\Paks\GameProject-WindowsNoEditor.pak'
textures.BASE = BASE170
tr = charger(); cor = json.load(open('corrections.json', encoding='utf-8'))
for k, v in json.load(open('traductions-bytecode.json', encoding='utf-8')).items(): tr.setdefault(k, v)
T170 = json.load(open(I + 'traductions-170.json', encoding='utf-8'))
for k, v in T170.items(): tr.setdefault(k, v)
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
LD = json.load(open(I + 'locres-diff.json', encoding='utf-8'))
modif = {(ns, k): ja2 for ns, k, ja1, ja2 in LD['modifiees']}
for r in json.load(open('messages-150.json', encoding='utf-8')):
    if (r['ns'], r['key']) in modif: continue
    add(r['ns'], r['key'], r['ja'], cor.get(r['ja'], r['fr']).replace('\\r', '\r').replace('\\n', '\n'))
for (ns, k), ja in modif.items(): add(ns, k, ja, t(ja))
for ns, k, ja in LD['nouvelles']: add(ns, k, ja, t(ja))
for ns, k, src in json.load(open(I + 'ftext-170.json', encoding='utf-8'))['texts']: add(ns, k, src, t(src))
D = json.load(open(I + 'ftext3-170.json', encoding='utf-8'))
for ns, k, src, f in D['ftext']:
    if not re.search(r'[\x00-\x08\x0b\x0c\x0e-\x1f]', src): add(ns, k, src, t(src))
for ns, k, src, f in json.load(open(I + 'ftext4-bytecode-170.json', encoding='utf-8')):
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
p = Pak(BASE170); C = json.load(open('couleurs.json', encoding='utf-8'))
C.update(json.load(open('couleurs-170-ajouts.json', encoding='utf-8'))); nc = 0; nf = 0
for n in [n for n in p.ents if n.startswith('GameProject/Content/IND/DataTable/') and n.endswith('.uexp') and ('olor' in n or 'DA_CarAsset' in n)]:
    try: ua, ue, k = remplacer(p.get(n[:-5] + '.uasset'), p.get(n), C, 'DA_' not in n)
    except ValueError as e: print('COULEURS: fichier laissé d''origine', n.split('/')[-1], str(e)[:120]); continue
    if k: F[n[:-5] + '.uasset'] = ua; F[n] = ue; nc += k; nf += 1
print('noms de couleurs remplacés', nc, 'dans', nf, 'fichiers')
TX = json.load(open(I + 'textures-170.json', encoding='utf-8'))
def carte(base_json, cat):
    c = json.load(open(base_json, encoding='utf-8'))
    for png, (chemin, st) in TX[cat].items(): c[png] = chemin
    tmp = I + 'carte-pak-%s.json' % cat; json.dump(c, open(tmp, 'w', encoding='utf-8'), ensure_ascii=False); return tmp
T, b1 = textures.construire(I + 'comic/carte.json', '@RACINE@/idac150/comic/final', '@RACINE@/idac150/comic/in')
print('BD reprises 1.50', len(T) // 2, 'échecs', len(b1)); F.update(T)
T, b2 = textures.construire(carte(I + 'comic/carte.json', 'comic'), I + 'comic/valide-bd', I + 'comic/in-nouveau')
print('BD nouvelles 1.70', len(T) // 2, 'échecs', len(b2)); [print(x) for x in b2[:10]]; F.update(T)
T, b3 = textures.construire(carte(I + 'ui/carte-valide.json', 'ui'), I + 'ui/valide', I + 'ui/in')
print('textures interface', len(T) // 2, 'échecs', len(b3)); [print(x) for x in b3[:20]]; F.update(T)
write_pak('IDAC-FR-170_99_P.pak', F)
print('fichiers dans le pak', len(F))
