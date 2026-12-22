# Pak français d'une version après la 2.71 : python construire_suite.py 280 | 300 | 321
# Même chaîne que construire271.py, versions enchaînées : textes 1.50 -> 2.10 puis traductions-231/271/280/300, diffs locres de chaque
# version, couleurs (ajouts de chaque version), images 2.10 puis BD et interface validées de chaque version (ui/valide, comic/final-nouveau).
# Les images que Sega a modifiées dans une version sans qu'on les refasse dans cette version ou une suivante sont retirées du pak.
import json, re, sys, os
sys.stdout.reconfigure(encoding='utf-8'); sys.path.insert(0, '.')
from connu import charger, regle2
from pak import locres_build, write_pak, Pak
import textures
CIBLE = sys.argv[1]
CHAINE = [v for v in ('231', '271', '280', '300', '321') if int(v) <= int(CIBLE)]
D_ = lambda v: '@RACINE@/idac%s/' % v
I7 = '@RACINE@/idac170/'; I2 = '@RACINE@/idac210/'; I = D_(CIBLE)
sys.path.insert(0, I)
from pakc import PakC
PAKS = '@JEU@/%s/App/%sDAC/WindowsNoEditor/GameProject/Content/Paks' % (CIBLE[0] + '.' + CIBLE[1:], '' if CIBLE == '321' else 'App/')   # 3.21 : App/DAC
cle = open(I + 'clef.txt').read().strip()
class Jeu:   # pak de base + patch _0_P chiffré par-dessus (2.71, 2.80) ; la 3.00 n'a qu'un pak complet
    def __init__(s, d):
        s.base = PakC(d + '/GameProject-WindowsNoEditor.pak', cle)
        s.patch = PakC(d + '/GameProject-WindowsNoEditor_0_P.pak', cle) if os.path.exists(d + '/GameProject-WindowsNoEditor_0_P.pak') else None
        s.ents = dict(s.base.ents)
        if s.patch: s.ents.update(s.patch.ents)
    def get(s, n): return s.patch.get(n) if s.patch and n in s.patch.ents else s.base.get(n)
J = Jeu(PAKS)
textures.Pak = lambda path: J   # les textures se réencodent sur les fichiers du jeu cible
for v in CHAINE:   # refus si une version n'est pas validée
    assert os.path.exists(D_(v) + 'ui/carte-valide.json'), 'version %s pas validée (ui/carte-valide.json absent)' % v
tr = charger(); cor = json.load(open('corrections.json', encoding='utf-8'))
for k, v in json.load(open('traductions-bytecode.json', encoding='utf-8')).items(): tr.setdefault(k, v)
for f in [I7 + 'traductions-170.json', I2 + 'traductions-210.json'] + [D_(v) + 'traductions-%s.json' % v for v in CHAINE]:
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
LDS = [json.load(open(d + 'locres-diff.json', encoding='utf-8')) for d in [I7, I2] + [D_(v) for v in CHAINE]]; LD = LDS[-1]
modif = {}
for L_ in LDS[:-1]:
    for ns, k, ja1, ja2 in L_['modifiees']: modif[(ns, k)] = ja2
    for ns, k, ja in L_['nouvelles']: modif[(ns, k)] = ja
for ns, k, ja1, ja2 in LD['modifiees']: modif[(ns, k)] = ja2
for r in json.load(open('messages-150.json', encoding='utf-8')):
    if (r['ns'], r['key']) in modif: continue
    add(r['ns'], r['key'], r['ja'], cor.get(r['ja'], r['fr']).replace('\\r', '\r').replace('\\n', '\n'))
for (ns, k), ja in modif.items(): add(ns, k, ja, t(ja))
for ns, k, ja in LD['nouvelles']: add(ns, k, ja, t(ja))
for ns, k, src in json.load(open(I + 'ftext-' + CIBLE + '.json', encoding='utf-8'))['texts']: add(ns, k, src, t(src))
D = json.load(open(I + 'ftext3-' + CIBLE + '.json', encoding='utf-8'))
for ns, k, src, f in D['ftext']:
    if not re.search(r'[\x00-\x08\x0b\x0c\x0e-\x1f]', src): add(ns, k, src, t(src))
for ns, k, src, f in json.load(open(I + 'ftext4-bytecode-' + CIBLE + '.json', encoding='utf-8')):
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
for v in ['170', '210'] + CHAINE:
    if os.path.exists('couleurs-%s-ajouts.json' % v): C.update(json.load(open('couleurs-%s-ajouts.json' % v, encoding='utf-8')))
nc = 0; nf = 0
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
T, bd = textures.construire(D_('231') + 'ui/carte-deplaces.json', I2 + 'ui/valide', '@RACINE@/idac150/ui/in')
print('textures déplacées en 2.31', len(T) // 2, 'échecs', len(bd)); [print(x) for x in bd[:20]]; F.update(T)
for v in CHAINE:
    d = D_(v)
    if os.path.exists(d + 'comic/carte-valide-bd.json'):
        T, b = textures.construire(d + 'comic/carte-valide-bd.json', d + 'comic/final-nouveau', d + 'comic/in-nouveau')
        print('BD nouvelles', v, len(T) // 2, 'échecs', len(b)); [print(x) for x in b[:10]]; F.update(T)
    T, b = textures.construire(d + 'ui/carte-valide.json', d + 'ui/valide', d + 'ui/in')
    print('textures interface', v, len(T) // 2, 'échecs', len(b)); [print(x) for x in b[:20]]; F.update(T)
    # 2.80 : la BD de l'extension KANDO est la BD story_5 au pixel près -> pages FR validées en 1.70, posées aux chemins KANDO
    if os.path.exists(d + 'comic/carte-kando-bd.json'):
        T, b = textures.construire(d + 'comic/carte-kando-bd.json', I7 + 'comic/valide-bd', I7 + 'comic/in-nouveau')
        print('BD KANDO (= story_5)', v, len(T) // 2, 'échecs', len(b)); [print(x) for x in b[:10]]; F.update(T)
    # 3.00 : la BD de l'extension TAIKEN est la BD story_4 de la 1.50 au pixel près -> pages FR de la 1.50
    if os.path.exists(d + 'comic/carte-taiken-bd.json'):
        T, b = textures.construire(d + 'comic/carte-taiken-bd.json', '@RACINE@/idac150/comic/final', '@RACINE@/idac150/comic/in')
        print('BD TAIKEN (= story_4)', v, len(T) // 2, 'échecs', len(b)); [print(x) for x in b[:10]]; F.update(T)
# images modifiées par Sega dans une version et refaites ni dans cette version ni après : l'ancienne traduction (autre contenu) est retirée
ex = set()
for i_, v in enumerate(CHAINE):
    d = D_(v)
    if v == '231' or not os.path.exists(d + 'textures-%s.json' % v): continue
    refaits = set()
    for w in CHAINE[i_:]:
        refaits |= set(json.load(open(D_(w) + 'ui/carte-valide.json', encoding='utf-8')).values())
        if os.path.exists(D_(w) + 'comic/carte-valide-bd.json'): refaits |= set(json.load(open(D_(w) + 'comic/carte-valide-bd.json', encoding='utf-8')).values())
    TXV = json.load(open(d + 'textures-%s.json' % v, encoding='utf-8'))
    ex |= {p for c in TXV.values() for p, st in c.values() if st == 'modifié' and p not in refaits and p + '.uexp' in F}
for p in sorted(ex): F.pop(p + '.uexp', None); F.pop(p + '.uasset', None)
print('anciennes traductions retirées (image modifiée par Sega)', len(ex)); [print(' ', p) for p in sorted(ex)]
write_pak('IDAC-FR-%s_99_P.pak' % CIBLE, F)
print('fichiers dans le pak', len(F))
